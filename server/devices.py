from datetime import datetime
from typing import List, Dict
import threading
import random


class BedPosition:
    def __init__(self, head_angle=0, leg_angle=0, height=70):
        self.head_angle = head_angle
        self.leg_angle = leg_angle
        self.height = height


class Bed:
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.position = BedPosition()
        self.status = "online"
        self.lock = threading.Lock()
    
    def set_position(self, head_angle: int, leg_angle: int, height: int) -> tuple:
        with self.lock:
            if not (0 <= head_angle <= 90):
                return False, "Kat glowy musi byc miedzy 0 a 90 stopni", "INVALID_ANGLE"
            if not (0 <= leg_angle <= 45):
                return False, "Kat nog musi byc miedzy 0 a 45 stopni", "INVALID_ANGLE"
            if not (50 <= height <= 100):
                return False, "Wysokosc musi byc miedzy 50 a 100 cm", "INVALID_HEIGHT"
            
            self.position.head_angle = head_angle
            self.position.leg_angle = leg_angle
            self.position.height = height
            return True, "Pozycja ustawiona", None
    
    def get_position(self) -> BedPosition:
        with self.lock:
            return BedPosition(
                self.position.head_angle,
                self.position.leg_angle,
                self.position.height
            )


class ICUBed(Bed):
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.patient_weight = 75.0
        self.weight_status = "stable"
    
    def get_patient_weight(self) -> Dict:
        with self.lock:
            fluctuation = random.uniform(-0.5, 0.5)
            current_weight = self.patient_weight + fluctuation
            
            return {
                "weight_kg": round(current_weight, 2),
                "timestamp": datetime.now().isoformat(),
                "measurement_status": self.weight_status
            }
    
    def set_patient_weight(self, weight: float):
        with self.lock:
            self.patient_weight = weight


class OrthoBed(Bed):
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.traction_force = 0.0
        self.max_traction = 15.0
    
    def set_traction(self, force: float) -> tuple:
        with self.lock:
            if force < 0:
                return False, "Sila trakcji nie moze byc ujemna", "INVALID_FORCE"
            if force > self.max_traction:
                return False, f"Sila trakcji przekracza maksymalny bezpieczny limit {self.max_traction} kg", "OVERLOAD_ERROR"
            
            self.traction_force = force
            return True, f"Trakcja ustawiona na {force} kg", None
    
    def get_traction(self) -> float:
        with self.lock:
            return self.traction_force


class PatientMonitor:
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.status = "online"
        self.lock = threading.Lock()
    
    def get_vital_signs(self) -> Dict:
        with self.lock:
            return {
                "device_id": self.device_id,
                "status": self.status
            }


class HeartMonitor(PatientMonitor):
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.current_bpm = 75
        self.history: List[Dict] = []
        self.max_history = 100
        self._generate_initial_history()
    
    def _generate_initial_history(self):
        base_time = datetime.now()
        for i in range(10):
            self.history.append({
                "bpm": random.randint(70, 80),
                "timestamp": base_time.isoformat()
            })
    
    def get_current_heart_rate(self) -> Dict:
        with self.lock:
            self.current_bpm = random.randint(70, 85)
            
            entry = {
                "bpm": self.current_bpm,
                "timestamp": datetime.now().isoformat()
            }
            self.history.append(entry)
            
            if len(self.history) > self.max_history:
                self.history.pop(0)
            
            if self.current_bpm < 60:
                status = "low"
            elif self.current_bpm > 100:
                status = "high"
            elif self.current_bpm > 120:
                status = "critical"
            else:
                status = "normal"
            
            return {
                "bpm": self.current_bpm,
                "status": status
            }
    
    def get_heart_rate_history(self, last_n: int) -> List[Dict]:
        with self.lock:
            if last_n <= 0:
                return []
            return self.history[-last_n:]


class OxygenMonitor(PatientMonitor):
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.spo2 = 98.0
        self.pulse_rate = 75
    
    def get_oxygen_level(self) -> Dict:
        with self.lock:
            self.spo2 = round(random.uniform(95.0, 99.0), 1)
            self.pulse_rate = random.randint(70, 85)
            
            if self.spo2 >= 97:
                quality = "good"
            elif self.spo2 >= 95:
                quality = "fair"
            else:
                quality = "poor"
            
            return {
                "spo2_percentage": self.spo2,
                "pulse_rate": self.pulse_rate,
                "timestamp": datetime.now().isoformat(),
                "quality": quality
            }


class RoomManager:
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.status = "online"
        self.temperature = 22.0
        self.target_temperature = 22.0
        self.lights_on = True
        self.light_level = 70
        self.lock = threading.Lock()
    
    def set_light(self, on: bool, brightness: int) -> tuple:
        with self.lock:
            if not (0 <= brightness <= 100):
                return False, "Jasnosc musi byc miedzy 0 a 100", "INVALID_BRIGHTNESS"
            
            self.lights_on = on
            if on:
                self.light_level = brightness
            else:
                self.light_level = 0
            
            return True, f"Swiatlo {'wlaczone' if on else 'wylaczone'}, jasnosc: {brightness}%", None
    
    def set_temperature(self, target: float) -> tuple:
        with self.lock:
            if not (18.0 <= target <= 28.0):
                return False, "Temperatura musi byc miedzy 18 a 28 stopni Celsjusza", "INVALID_TEMPERATURE"
            
            self.target_temperature = target
            self.temperature = target
            return True, f"Temperatura ustawiona na {target}°C", None
    
    def get_environment(self) -> Dict:
        with self.lock:
            return {
                "temperature_celsius": self.temperature,
                "light_level": self.light_level,
                "lights_on": self.lights_on
            }


class DeviceRegistry:
    def __init__(self):
        self.devices: Dict[str, object] = {}
        self.lock = threading.Lock()
    
    def register_device(self, device):
        with self.lock:
            self.devices[device.device_id] = device
    
    def get_device(self, device_id: str):
        with self.lock:
            return self.devices.get(device_id)
    
    def list_devices(self, device_type_filter: str = "") -> List[Dict]:
        with self.lock:
            device_list = []
            for device_id, device in self.devices.items():
                device_type = type(device).__name__
                
                if device_type_filter and device_type_filter.lower() not in device_type.lower():
                    continue
                
                device_list.append({
                    "device_id": device_id,
                    "device_type": device_type,
                    "location": device.location,
                    "status": device.status
                })
            
            return device_list