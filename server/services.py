import grpc
from concurrent import futures
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'generated'))

import hospital_pb2
import hospital_pb2_grpc
from devices import DeviceRegistry, ICUBed, OrthoBed, HeartMonitor, OxygenMonitor, RoomManager


class ICUBedServiceImpl(hospital_pb2_grpc.ICUBedServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetPosition(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device:
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="Urzadzenie nie znalezione",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Urzadzenie {request.device_id} nie znalezione"
                )
            )
        
        if not isinstance(device, ICUBed):
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="To nie jest lozko ICU",
                error=hospital_pb2.ErrorResponse(
                    error_code="INVALID_DEVICE_TYPE",
                    message="To nie jest lozko ICU"
                )
            )
        
        success, message, error_code = device.set_position(
            request.position.head_angle,
            request.position.leg_angle,
            request.position.height
        )
        
        if success:
            return hospital_pb2.SetPositionResponse(
                success=True,
                message=message
            )
        else:
            return hospital_pb2.SetPositionResponse(
                success=False,
                message=message,
                error=hospital_pb2.ErrorResponse(
                    error_code=error_code,
                    message=message
                )
            )
    
    def GetPosition(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, ICUBed):
            return hospital_pb2.GetPositionResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Lozko ICU {request.device_id} nie znalezione"
                )
            )
        
        position = device.get_position()
        return hospital_pb2.GetPositionResponse(
            position=hospital_pb2.BedPosition(
                head_angle=position.head_angle,
                leg_angle=position.leg_angle,
                height=position.height
            )
        )
    
    def GetPatientWeight(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, ICUBed):
            return hospital_pb2.GetPatientWeightResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Lozko ICU {request.device_id} nie znalezione"
                )
            )
        
        weight_data = device.get_patient_weight()
        return hospital_pb2.GetPatientWeightResponse(
            weight=hospital_pb2.PatientWeight(
                weight_kg=weight_data["weight_kg"],
                timestamp=weight_data["timestamp"],
                measurement_status=weight_data["measurement_status"]
            )
        )


class OrthoBedServiceImpl(hospital_pb2_grpc.OrthoBedServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetPosition(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="Lozko ortopedyczne nie znalezione",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Lozko ortopedyczne {request.device_id} nie znalezione"
                )
            )
        
        success, message, error_code = device.set_position(
            request.position.head_angle,
            request.position.leg_angle,
            request.position.height
        )
        
        if success:
            return hospital_pb2.SetPositionResponse(success=True, message=message)
        else:
            return hospital_pb2.SetPositionResponse(
                success=False,
                message=message,
                error=hospital_pb2.ErrorResponse(error_code=error_code, message=message)
            )
    
    def GetPosition(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.GetPositionResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Lozko ortopedyczne {request.device_id} nie znalezione"
                )
            )
        
        position = device.get_position()
        return hospital_pb2.GetPositionResponse(
            position=hospital_pb2.BedPosition(
                head_angle=position.head_angle,
                leg_angle=position.leg_angle,
                height=position.height
            )
        )
    
    def SetTraction(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.SetTractionResponse(
                success=False,
                message="Lozko ortopedyczne nie znalezione",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Lozko ortopedyczne {request.device_id} nie znalezione"
                )
            )
        
        success, message, error_code = device.set_traction(request.traction_force)
        
        if success:
            return hospital_pb2.SetTractionResponse(success=True, message=message)
        else:
            return hospital_pb2.SetTractionResponse(
                success=False,
                message=message,
                error=hospital_pb2.ErrorResponse(error_code=error_code, message=message)
            )


class HeartMonitorServiceImpl(hospital_pb2_grpc.HeartMonitorServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def GetVitalSigns(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetVitalSignsResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Monitor serca {request.device_id} nie znaleziony"
                )
            )
        
        vital_signs = device.get_vital_signs()
        return hospital_pb2.GetVitalSignsResponse(
            device_id=vital_signs["device_id"],
            status=vital_signs["status"]
        )
    
    def GetCurrentHeartRate(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetCurrentHeartRateResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Monitor serca {request.device_id} nie znaleziony"
                )
            )
        
        hr_data = device.get_current_heart_rate()
        return hospital_pb2.GetCurrentHeartRateResponse(
            bpm=hr_data["bpm"],
            status=hr_data["status"]
        )
    
    def GetHeartRateHistory(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetHeartRateHistoryResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Monitor serca {request.device_id} nie znaleziony"
                )
            )
        
        history = device.get_heart_rate_history(request.last_n_readings)
        
        history_entries = [
            hospital_pb2.HeartRateEntry(
                bpm=entry["bpm"],
                timestamp=entry["timestamp"]
            )
            for entry in history
        ]
        
        return hospital_pb2.GetHeartRateHistoryResponse(history=history_entries)


class OxygenMonitorServiceImpl(hospital_pb2_grpc.OxygenMonitorServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def GetVitalSigns(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OxygenMonitor):
            return hospital_pb2.GetVitalSignsResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Monitor tlenu {request.device_id} nie znaleziony"
                )
            )
        
        vital_signs = device.get_vital_signs()
        return hospital_pb2.GetVitalSignsResponse(
            device_id=vital_signs["device_id"],
            status=vital_signs["status"]
        )
    
    def GetOxygenLevel(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OxygenMonitor):
            return hospital_pb2.GetOxygenLevelResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Monitor tlenu {request.device_id} nie znaleziony"
                )
            )
        
        oxy_data = device.get_oxygen_level()
        return hospital_pb2.GetOxygenLevelResponse(
            reading=hospital_pb2.OxygenReading(
                spo2_percentage=oxy_data["spo2_percentage"],
                pulse_rate=oxy_data["pulse_rate"],
                timestamp=oxy_data["timestamp"],
                quality=oxy_data["quality"]
            )
        )


class RoomManagerServiceImpl(hospital_pb2_grpc.RoomManagerServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetLight(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.SetLightResponse(
                success=False,
                message="Menedzer pokoju nie znaleziony",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Menedzer pokoju {request.device_id} nie znaleziony"
                )
            )
        
        success, message, error_code = device.set_light(request.on, request.brightness)
        
        if success:
            return hospital_pb2.SetLightResponse(success=True, message=message)
        else:
            return hospital_pb2.SetLightResponse(
                success=False,
                message=message,
                error=hospital_pb2.ErrorResponse(error_code=error_code, message=message)
            )
    
    def SetTemperature(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.SetTemperatureResponse(
                success=False,
                message="Menedzer pokoju nie znaleziony",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Menedzer pokoju {request.device_id} nie znaleziony"
                )
            )
        
        success, message, error_code = device.set_temperature(request.target_celsius)
        
        if success:
            return hospital_pb2.SetTemperatureResponse(success=True, message=message)
        else:
            return hospital_pb2.SetTemperatureResponse(
                success=False,
                message=message,
                error=hospital_pb2.ErrorResponse(error_code=error_code, message=message)
            )
    
    def GetRoomEnvironment(self, request, context):
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.GetRoomEnvironmentResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Menedzer pokoju {request.device_id} nie znaleziony"
                )
            )
        
        env = device.get_environment()
        return hospital_pb2.GetRoomEnvironmentResponse(
            environment=hospital_pb2.RoomEnvironment(
                temperature_celsius=env["temperature_celsius"],
                light_level=env["light_level"],
                lights_on=env["lights_on"]
            )
        )


class DeviceDiscoveryServiceImpl(hospital_pb2_grpc.DeviceDiscoveryServiceServicer):
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def ListDevices(self, request, context):
        devices = self.registry.list_devices(request.device_type_filter)
        
        device_infos = [
            hospital_pb2.DeviceInfo(
                device_id=device["device_id"],
                device_type=device["device_type"],
                location=device["location"],
                status=device["status"]
            )
            for device in devices
        ]
        
        return hospital_pb2.ListDevicesResponse(devices=device_infos)