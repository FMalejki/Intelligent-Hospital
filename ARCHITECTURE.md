# Architektura Systemu - Intelligent Hospital

## 🎯 Decyzje projektowe i uzasadnienia

### 1. Wybór middleware: gRPC

**Uzasadnienie:**
- **Wydajność**: Protocol Buffers są bardziej efektywne niż JSON/XML
- **Silne typowanie**: Automatyczna walidacja typów w czasie kompilacji
- **Wielojęzyczność**: Natywne wsparcie dla Python i Java
- **Streaming**: Możliwość przesyłania danych w czasie rzeczywistym (historia tętna)
- **HTTP/2**: Multiplexing, kompresja nagłówków

### 2. Architektura usług

#### Osobne serwisy dla podtypów urządzeń

```protobuf
service ICUBedService { ... }
service OrthoBedService { ... }
service HeartMonitorService { ... }
```

**Zamiast:**
```protobuf
service BedService {
  rpc SetPosition(...);
  rpc GetPatientWeight(...);  // tylko dla ICU
  rpc SetTraction(...);       // tylko dla Ortho
}
```

**Uzasadnienie:**
- **Single Responsibility Principle**: Każdy serwis ma jasno określoną odpowiedzialność
- **Type Safety**: Klient nie może wywołać `GetPatientWeight` na łóżku ortopedycznym
- **Łatwiejsza rozbudowa**: Dodanie nowego typu nie wpływa na istniejące
- **Zgodność z zadaniem**: "minimalizacja liczby instancji eksponowanych usług, ale bez ekstremizmu"

### 3. Struktury danych

#### BedPosition jako struktura

```protobuf
message BedPosition {
  int32 head_angle = 1;
  int32 leg_angle = 2;
  int32 height = 3;
}
```

**Zamiast trzech osobnych parametrów:**
```protobuf
rpc SetPosition(int32 head, int32 leg, int32 height)
```

**Uzasadnienie:**
- **Atomowość**: Pozycja jest jedną logiczną jednostką
- **Efektywność**: Jedno wywołanie RPC zamiast trzech
- **Rozszerzalność**: Łatwo dodać nowe pola (np. `tilt_angle`)
- **Zgodność z zadaniem**: "bogate interfejsy IDL - struktury"

### 4. Historia jako sekwencja

```protobuf
message GetHeartRateHistoryResponse {
  repeated HeartRateEntry history = 1;
}
```

**Uzasadnienie:**
- **Efektywność**: Wszystkie dane w jednym przesyle
- **Demonstracja sekwencji**: Zgodność z wymaganiem "używać sekwencji"
- **Analiza trendów**: Klient może analizować dane lokalnie

### 5. Obsługa błędów

```protobuf
message ErrorResponse {
  string error_code = 1;
  string message = 2;
  string details = 3;
}
```

**Wzorzec użycia:**
```protobuf
message SetPositionResponse {
  bool success = 1;
  string message = 2;
  ErrorResponse error = 3;
}
```

**Uzasadnienie:**
- **Strukturyzowane błędy**: Kody błędów (OVERLOAD_ERROR, INVALID_ANGLE)
- **Zgodność z zadaniem**: "deklaracja i zgłaszanie wyjątków"
- **Debugowanie**: Szczegółowe informacje o błędzie
- **Nie używamy gRPC status codes**: Bardziej elastyczne rozwiązanie

### 6. Device Registry Pattern

```python
class DeviceRegistry:
    def __init__(self):
        self.devices: Dict[str, object] = {}
        self.lock = threading.Lock()
```

**Uzasadnienie:**
- **Centralizacja**: Jeden punkt dostępu do wszystkich urządzeń
- **Thread-safety**: Lock zapewnia bezpieczny dostęp wielowątkowy
- **Discovery**: Łatwe listowanie urządzeń
- **Loose coupling**: Serwisy nie muszą znać implementacji urządzeń

### 7. Wielowątkowość serwera

```python
server = grpc.server(
    futures.ThreadPoolExecutor(max_workers=10)
)
```

**+ Thread-safe urządzenia:**
```python
class Bed:
    def __init__(self):
        self.lock = threading.Lock()
    
    def set_position(self):
        with self.lock:
            # operacje na stanie
```

**Uzasadnienie:**
- **Równoczesność**: Obsługa wielu klientów jednocześnie
- **Zgodność z zadaniem**: "wielowątkowość strony serwerowej"
- **Bezpieczeństwo**: Lock na poziomie urządzenia zapobiega race conditions
- **Skalowalność**: 10 wątków wystarczy dla demonstracji

### 8. Dwa serwery zamiast jednego

```yaml
services:
  server_ground_floor:
    command: ["--floor", "ground", "--port", "50051"]
  
  server_first_floor:
    command: ["--floor", "first", "--port", "50051"]
```

**Uzasadnienie:**
- **Zgodność z zadaniem**: "na co najmniej dwóch instancjach serwerów"
- **Separacja logiczna**: Parter vs. pierwsze piętro
- **Demonstracja rozproszenia**: Rzeczywiste osobne procesy
- **Izolacja błędów**: Awaria jednego serwera nie wpływa na drugi

### 9. Docker Compose zamiast ręcznego uruchamiania

**Uzasadnienie:**
- **Zgodność z zadaniem**: "użycie Dockera to strzał w dziesiątkę"
- **Prostota**: Jedno polecenie uruchamia cały system
- **Sieć**: Automatyczna konfiguracja komunikacji między kontenerami
- **Powtarzalność**: Identyczne środowisko na każdej maszynie
- **Demonstracja**: Prowadzący nie musi niczego instalować

### 10. Java dla klienta, Python dla serwera

**Uzasadnienie:**
- **Zgodność z zadaniem**: "dwa różne języki"
- **Demonstracja gRPC**: Pokazuje wielojęzyczność middleware
- **Różne paradygmaty**: OOP (Java) vs. funkcyjny/OOP (Python)
- **Praktyczność**: Python szybszy w prototypowaniu, Java lepszy dla klientów

## 🏗️ Wzorce projektowe

### 1. Service Layer Pattern
Separacja logiki biznesowej (devices.py) od warstwy komunikacji (services.py)

### 2. Registry Pattern
DeviceRegistry jako centralny rejestr wszystkich urządzeń

### 3. Factory Pattern (implicit)
Funkcje `create_ground_floor_devices()` i `create_first_floor_devices()`

### 4. Facade Pattern
Klient używa prostego interfejsu, ukrywającego złożoność gRPC

## 📊 Metryki systemu

### Liczba urządzeń: 14
- 4 ICU Beds
- 2 Ortho Beds
- 3 Heart Monitors
- 3 Oxygen Monitors
- 2 Room Managers

### Liczba serwisów gRPC: 6
- ICUBedService
- OrthoBedService
- HeartMonitorService
- OxygenMonitorService
- RoomManagerService
- DeviceDiscoveryService

### Liczba operacji: 15
- SetPosition (Bed) x2
- GetPosition (Bed) x2
- GetPatientWeight (ICU)
- SetTraction (Ortho)
- GetVitalSigns (Monitor) x2
- GetCurrentHeartRate (Heart)
- GetHeartRateHistory (Heart)
- GetOxygenLevel (Oxygen)
- SetLight (Room)
- SetTemperature (Room)
- GetRoomEnvironment (Room)
- ListDevices (Discovery)

## 🔒 Bezpieczeństwo wątków

### Poziomy synchronizacji:

1. **DeviceRegistry**: Lock na całym rejestrze
2. **Device**: Lock na każdym urządzeniu osobno
3. **gRPC ThreadPool**: Automatyczna izolacja żądań

### Dlaczego to działa:

```python
# Scenariusz: Dwóch klientów zmienia pozycję tego samego łóżka

# Klient 1                    # Klient 2
bed.set_position(45, 15, 75)  bed.set_position(30, 10, 80)
  ↓                             ↓
with self.lock:               with self.lock:  # czeka
  self.position = ...           self.position = ...
  ↓                             ↓
return                        return
```

## 🎓 Zgodność z wymaganiami zadania

| Wymaganie | Realizacja | Lokalizacja |
|-----------|------------|-------------|
| Bogate interfejsy IDL | Struktury, sekwencje, wyjątki | hospital.proto |
| Hierarchia typów | Bed→ICU/Ortho, Monitor→Heart/Oxygen | hospital.proto |
| 2-3 typy urządzeń | 3 typy: Bed, Monitor, RoomManager | devices.py |
| Podtypy | ICU/Ortho Bed, Heart/Oxygen Monitor | devices.py |
| ~10 instancji | 14 instancji | server.py |
| 2 instancje serwerów | Ground Floor, First Floor | docker-compose.yml |
| Klient bez restartu | Interaktywne menu | HospitalClient.java |
| Discovery | ListDevices | DeviceDiscoveryService |
| Wielowątkowość | ThreadPoolExecutor + Lock | server.py, devices.py |
| Dwa języki | Python (serwer), Java (klient) | - |
| Docker | Dockerfile + docker-compose | Dockerfile, docker-compose.yml |

## 📈 Możliwe rozszerzenia

1. **Reverse Proxy**: Nginx jako load balancer przed serwerami
2. **TLS**: Szyfrowanie komunikacji
3. **Autentykacja**: JWT tokens dla klientów
4. **Persistence**: Zapis stanu urządzeń do bazy danych
5. **Monitoring**: Prometheus + Grafana
6. **Streaming**: Real-time updates dla monitorów
7. **REST Gateway**: gRPC-Gateway dla REST API