"""
gRPC service implementations for the Intelligent Hospital system.
"""

import grpc
from concurrent import futures
import sys
import os

# Add the generated proto files to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'generated'))

import hospital_pb2
import hospital_pb2_grpc
from devices import DeviceRegistry, ICUBed, OrthoBed, HeartMonitor, OxygenMonitor, RoomManager


class ICUBedServiceImpl(hospital_pb2_grpc.ICUBedServiceServicer):
    """Implementation of ICU Bed Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetPosition(self, request, context):
        """Set bed position"""
        device = self.registry.get_device(request.device_id)
        
        if not device:
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="Device not found",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Device {request.device_id} not found"
                )
            )
        
        if not isinstance(device, ICUBed):
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="Device is not an ICU bed",
                error=hospital_pb2.ErrorResponse(
                    error_code="INVALID_DEVICE_TYPE",
                    message="Device is not an ICU bed"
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
        """Get bed position"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, ICUBed):
            return hospital_pb2.GetPositionResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"ICU bed {request.device_id} not found"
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
        """Get patient weight"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, ICUBed):
            return hospital_pb2.GetPatientWeightResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"ICU bed {request.device_id} not found"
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
    """Implementation of Orthopedic Bed Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetPosition(self, request, context):
        """Set bed position"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.SetPositionResponse(
                success=False,
                message="Ortho bed not found",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Ortho bed {request.device_id} not found"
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
        """Get bed position"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.GetPositionResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Ortho bed {request.device_id} not found"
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
        """Set traction force"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OrthoBed):
            return hospital_pb2.SetTractionResponse(
                success=False,
                message="Ortho bed not found",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Ortho bed {request.device_id} not found"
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
    """Implementation of Heart Monitor Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def GetVitalSigns(self, request, context):
        """Get vital signs status"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetVitalSignsResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Heart monitor {request.device_id} not found"
                )
            )
        
        vital_signs = device.get_vital_signs()
        return hospital_pb2.GetVitalSignsResponse(
            device_id=vital_signs["device_id"],
            status=vital_signs["status"]
        )
    
    def GetCurrentHeartRate(self, request, context):
        """Get current heart rate"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetCurrentHeartRateResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Heart monitor {request.device_id} not found"
                )
            )
        
        hr_data = device.get_current_heart_rate()
        return hospital_pb2.GetCurrentHeartRateResponse(
            bpm=hr_data["bpm"],
            status=hr_data["status"]
        )
    
    def GetHeartRateHistory(self, request, context):
        """Get heart rate history"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, HeartMonitor):
            return hospital_pb2.GetHeartRateHistoryResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Heart monitor {request.device_id} not found"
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
    """Implementation of Oxygen Monitor Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def GetVitalSigns(self, request, context):
        """Get vital signs status"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OxygenMonitor):
            return hospital_pb2.GetVitalSignsResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Oxygen monitor {request.device_id} not found"
                )
            )
        
        vital_signs = device.get_vital_signs()
        return hospital_pb2.GetVitalSignsResponse(
            device_id=vital_signs["device_id"],
            status=vital_signs["status"]
        )
    
    def GetOxygenLevel(self, request, context):
        """Get oxygen saturation level"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, OxygenMonitor):
            return hospital_pb2.GetOxygenLevelResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Oxygen monitor {request.device_id} not found"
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
    """Implementation of Room Manager Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def SetLight(self, request, context):
        """Set room lighting"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.SetLightResponse(
                success=False,
                message="Room manager not found",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Room manager {request.device_id} not found"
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
        """Set room temperature"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.SetTemperatureResponse(
                success=False,
                message="Room manager not found",
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Room manager {request.device_id} not found"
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
        """Get room environment"""
        device = self.registry.get_device(request.device_id)
        
        if not device or not isinstance(device, RoomManager):
            return hospital_pb2.GetRoomEnvironmentResponse(
                error=hospital_pb2.ErrorResponse(
                    error_code="DEVICE_NOT_FOUND",
                    message=f"Room manager {request.device_id} not found"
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
    """Implementation of Device Discovery Service"""
    
    def __init__(self, registry: DeviceRegistry):
        self.registry = registry
    
    def ListDevices(self, request, context):
        """List all available devices"""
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

# Made with Bob
