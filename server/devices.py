"""
Device implementations for the Intelligent Hospital system.
Each device maintains its state and provides methods for state manipulation.
"""

from datetime import datetime
from typing import List, Dict
import threading
import random


class BedPosition:
    """Represents bed position state"""
    def __init__(self, head_angle=0, leg_angle=0, height=70):
        self.head_angle = head_angle
        self.leg_angle = leg_angle
        self.height = height


class Bed:
    """Base class for hospital beds"""
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.position = BedPosition()
        self.status = "online"
        self.lock = threading.Lock()
    
    def set_position(self, head_angle: int, leg_angle: int, height: int) -> tuple:
        """Set bed position with validation"""
        with self.lock:
            if not (0 <= head_angle <= 90):
                return False, "Head angle must be between 0 and 90 degrees", "INVALID_ANGLE"
            if not (0 <= leg_angle <= 45):
                return False, "Leg angle must be between 0 and 45 degrees", "INVALID_ANGLE"
            if not (50 <= height <= 100):
                return False, "Height must be between 50 and 100 cm", "INVALID_HEIGHT"
            
            self.position.head_angle = head_angle
            self.position.leg_angle = leg_angle
            self.position.height = height
            return True, "Position set successfully", None
    
    def get_position(self) -> BedPosition:
        """Get current bed position"""
        with self.lock:
            return BedPosition(
                self.position.head_angle,
                self.position.leg_angle,
                self.position.height
            )


class ICUBed(Bed):
    """ICU bed with integrated weight sensor"""
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.patient_weight = 75.0  # Default weight in kg
        self.weight_status = "stable"
    
    def get_patient_weight(self) -> Dict:
        """Get patient weight with timestamp"""
        with self.lock:
            # Simulate slight weight fluctuations
            fluctuation = random.uniform(-0.5, 0.5)
            current_weight = self.patient_weight + fluctuation
            
            return {
                "weight_kg": round(current_weight, 2),
                "timestamp": datetime.now().isoformat(),
                "measurement_status": self.weight_status
            }
    
    def set_patient_weight(self, weight: float):
        """Set patient weight (for simulation)"""
        with self.lock:
            self.patient_weight = weight


class OrthoBed(Bed):
    """Orthopedic bed with traction system"""
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.traction_force = 0.0  # in kg
        self.max_traction = 15.0  # Maximum safe traction force
    
    def set_traction(self, force: float) -> tuple:
        """Set traction force with overload protection"""
        with self.lock:
            if force < 0:
                return False, "Traction force cannot be negative", "INVALID_FORCE"
            if force > self.max_traction:
                return False, f"Traction force exceeds maximum safe limit of {self.max_traction} kg", "OVERLOAD_ERROR"
            
            self.traction_force = force
            return True, f"Traction set to {force} kg", None
    
    def get_traction(self) -> float:
        """Get current traction force"""
        with self.lock:
            return self.traction_force


class PatientMonitor:
    """Base class for patient monitoring devices"""
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.status = "online"
        self.lock = threading.Lock()
    
    def get_vital_signs(self) -> Dict:
        """Get basic vital signs status"""
        with self.lock:
            return {
                "device_id": self.device_id,
                "status": self.status
            }


class HeartMonitor(PatientMonitor):
    """Heart rate monitor with history tracking"""
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.current_bpm = 75
        self.history: List[Dict] = []
        self.max_history = 100
        # Initialize with some history
        self._generate_initial_history()
    
    def _generate_initial_history(self):
        """Generate initial heart rate history"""
        base_time = datetime.now()
        for i in range(10):
            self.history.append({
                "bpm": random.randint(70, 80),
                "timestamp": base_time.isoformat()
            })
    
    def get_current_heart_rate(self) -> Dict:
        """Get current heart rate with status"""
        with self.lock:
            # Simulate heart rate variation
            self.current_bpm = random.randint(70, 85)
            
            # Add to history
            entry = {
                "bpm": self.current_bpm,
                "timestamp": datetime.now().isoformat()
            }
            self.history.append(entry)
            
            # Maintain history size
            if len(self.history) > self.max_history:
                self.history.pop(0)
            
            # Determine status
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
        """Get last N heart rate readings"""
        with self.lock:
            if last_n <= 0:
                return []
            return self.history[-last_n:]


class OxygenMonitor(PatientMonitor):
    """Oxygen saturation monitor"""
    def __init__(self, device_id: str, location: str):
        super().__init__(device_id, location)
        self.spo2 = 98.0
        self.pulse_rate = 75
    
    def get_oxygen_level(self) -> Dict:
        """Get oxygen saturation reading"""
        with self.lock:
            # Simulate readings
            self.spo2 = round(random.uniform(95.0, 99.0), 1)
            self.pulse_rate = random.randint(70, 85)
            
            # Determine quality based on SpO2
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
    """Room environment management system"""
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.status = "online"
        self.temperature = 22.0  # Celsius
        self.target_temperature = 22.0
        self.lights_on = True
        self.light_level = 70  # 0-100
        self.lock = threading.Lock()
    
    def set_light(self, on: bool, brightness: int) -> tuple:
        """Control room lighting"""
        with self.lock:
            if not (0 <= brightness <= 100):
                return False, "Brightness must be between 0 and 100", "INVALID_BRIGHTNESS"
            
            self.lights_on = on
            if on:
                self.light_level = brightness
            else:
                self.light_level = 0
            
            return True, f"Lights {'on' if on else 'off'}, brightness: {brightness}%", None
    
    def set_temperature(self, target: float) -> tuple:
        """Set target room temperature"""
        with self.lock:
            if not (18.0 <= target <= 28.0):
                return False, "Temperature must be between 18 and 28 degrees Celsius", "INVALID_TEMPERATURE"
            
            self.target_temperature = target
            # Simulate gradual temperature change
            self.temperature = target
            return True, f"Temperature set to {target}°C", None
    
    def get_environment(self) -> Dict:
        """Get current room environment"""
        with self.lock:
            return {
                "temperature_celsius": self.temperature,
                "light_level": self.light_level,
                "lights_on": self.lights_on
            }


class DeviceRegistry:
    """Central registry for all hospital devices"""
    def __init__(self):
        self.devices: Dict[str, object] = {}
        self.lock = threading.Lock()
    
    def register_device(self, device):
        """Register a device"""
        with self.lock:
            self.devices[device.device_id] = device
    
    def get_device(self, device_id: str):
        """Get device by ID"""
        with self.lock:
            return self.devices.get(device_id)
    
    def list_devices(self, device_type_filter: str = "") -> List[Dict]:
        """List all devices with optional type filter"""
        with self.lock:
            device_list = []
            for device_id, device in self.devices.items():
                device_type = type(device).__name__
                
                # Apply filter if specified
                if device_type_filter and device_type_filter.lower() not in device_type.lower():
                    continue
                
                device_list.append({
                    "device_id": device_id,
                    "device_type": device_type,
                    "location": device.location,
                    "status": device.status
                })
            
            return device_list

# Made with Bob
