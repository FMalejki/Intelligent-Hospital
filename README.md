# Intelligent Hospital System - Zadanie A1

System zdalnego zarządzania urządzeniami inteligentnego szpitala z wykorzystaniem middleware gRPC i konteneryzacji Docker.

## ✅ Status: System w pełni funkcjonalny w Docker!

System został pomyślnie wdrożony z rozwiązaniem problemu gRPC NameResolver (szczegóły: [GitHub Issue #10853](https://github.com/grpc/grpc-java/issues/10853)).

**Kluczowe rozwiązanie:** Użycie Maven Shade Plugin z `ServicesResourceTransformer` zamiast Assembly Plugin do prawidłowego mergowania plików `META-INF/services`.

## 📋 Spis treści

- [Opis projektu](#opis-projektu)
- [Architektura systemu](#architektura-systemu)
- [Technologie](#technologie)
- [Struktura projektu](#struktura-projektu)
- [Urządzenia](#urządzenia)
- [Instalacja i uruchomienie](#instalacja-i-uruchomienie)
- [Użytkowanie](#użytkowanie)
- [Funkcjonalności](#funkcjonalności)

## 📖 Opis projektu

System "Inteligentny Szpital" to rozproszona aplikacja umożliwiająca zdalne zarządzanie urządzeniami medycznymi w szpitalu. System składa się z:

- **Serwera Python** - zarządza urządzeniami medycznymi (2 instancje: parter i pierwsze piętro)
- **Klienta Java** - interaktywny interfejs konsolowy do sterowania urządzeniami
- **Middleware gRPC** - komunikacja między komponentami
- **Docker** - konteneryzacja i orkiestracja

## 🏗️ Architektura systemu

### Komponenty

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Network                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Server     │  │   Server     │  │    Client    │      │
│  │ Ground Floor │  │ First Floor  │  │    (Java)    │      │
│  │  (Python)    │  │  (Python)    │  │              │      │
│  │  Port 50051  │  │  Port 50051  │  │              │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                      gRPC                                     │
└─────────────────────────────────────────────────────────────┘
```

### Urządzenia (14 instancji)

**Parter (8 urządzeń):**
- 3x ICU Bed (łóżka intensywnej opieki z wagą pacjenta)
- 2x Heart Monitor (monitory tętna z historią)
- 2x Oxygen Monitor (pulsoksymetry)
- 1x Room Manager (zarządzanie salą)

**Pierwsze piętro (6 urządzeń):**
- 2x Ortho Bed (łóżka ortopedyczne z wyciągiem)
- 1x ICU Bed (łóżko pooperacyjne)
- 1x Heart Monitor
- 1x Oxygen Monitor
- 2x Room Manager

## 🛠️ Technologie

### Serwer (Python)
- Python 3.11
- gRPC 1.60.0
- Protocol Buffers 3
- Threading (wielowątkowość)

### Klient (Java)
- Java 11
- gRPC Java 1.60.0
- Maven 3.9
- Protocol Buffers

### Infrastruktura
- Docker & Docker Compose
- Sieć bridge Docker

## 📁 Struktura projektu

```
inteligent_hospital/
├── hospital.proto              # Definicje IDL (Protocol Buffers)
├── docker-compose.yml          # Orkiestracja kontenerów
├── README.md                   # Dokumentacja
│
├── server/                     # Serwer Python
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── generate_proto.sh       # Skrypt generowania kodu gRPC
│   ├── devices.py              # Implementacje urządzeń
│   ├── services.py             # Implementacje usług gRPC
│   └── server.py               # Główny serwer
│
└── client/                     # Klient Java
    ├── Dockerfile
    ├── pom.xml                 # Konfiguracja Maven
    └── src/main/java/hospital/client/
        └── HospitalClient.java # Interaktywny klient
```

## 🔧 Instalacja i uruchomienie

### Wymagania

- Docker Desktop (lub Docker Engine + Docker Compose)
- 4 GB RAM
- 2 GB wolnego miejsca na dysku

### Uruchomienie z Docker Compose (ZALECANE)

1. **Przejdź do katalogu projektu:**
   ```bash
   cd inteligent_hospital
   ```

2. **Zbuduj i uruchom wszystkie kontenery:**
   ```bash
   docker-compose up --build
   ```

3. **Klient uruchomi się automatycznie** w trybie interaktywnym.

4. **Zatrzymanie systemu:**
   ```bash
   docker-compose down
   ```

### Uruchomienie w trybie detached (w tle)

```bash
# Uruchom serwery w tle
docker-compose up -d server_ground_floor server_first_floor

# Poczekaj chwilę na uruchomienie serwerów

# Uruchom klienta interaktywnie
docker-compose run --rm client
```

### Uruchomienie bez Dockera (rozwojowe)

#### Serwer Python:

```bash
cd server

# Zainstaluj zależności
pip install -r requirements.txt

# Wygeneruj kod gRPC
./generate_proto.sh

# Uruchom serwer parter
python server.py --floor ground --port 50051

# W drugim terminalu - serwer pierwsze piętro
python server.py --floor first --port 50052
```

#### Klient Java:

```bash
cd client

# Zbuduj projekt
mvn clean package

# Uruchom klienta
java -jar target/intelligent-hospital-client-1.0-SNAPSHOT-jar-with-dependencies.jar
```

## 💻 Użytkowanie

### Menu główne klienta

Po uruchomieniu klienta zobaczysz menu:

```
================================================================================
INTELLIGENT HOSPITAL CONTROL SYSTEM
================================================================================

Main Menu:
1. List all devices
2. Control device
0. Exit
Choose option:
```

### Listowanie urządzeń

Wybierz opcję `1`, aby zobaczyć wszystkie dostępne urządzenia:

```
================================================================================
AVAILABLE DEVICES
================================================================================

Ground Floor:
--------------------------------------------------------------------------------
  icu_bed_101               | ICUBed               | Ground Floor - ICU Room 101
  icu_bed_102               | ICUBed               | Ground Floor - ICU Room 102
  heart_monitor_101         | HeartMonitor         | Ground Floor - ICU Room 101
  ...

First Floor:
--------------------------------------------------------------------------------
  ortho_bed_201             | OrthoBed             | First Floor - Orthopedics Room 201
  ...
```

### Sterowanie urządzeniami

Wybierz opcję `2`, następnie:

1. Podaj ID urządzenia (np. `icu_bed_101`)
2. Wybierz typ urządzenia:
   - 1: ICU Bed
   - 2: Orthopedic Bed
   - 3: Heart Monitor
   - 4: Oxygen Monitor
   - 5: Room Manager

### Przykłady operacji

#### ICU Bed (Łóżko ICU)

```
--- ICU Bed Control: icu_bed_101 ---
1. Set Position
2. Get Position
3. Get Patient Weight
Choose action: 1

Head angle (0-90): 45
Leg angle (0-45): 15
Height (50-100 cm): 75
✓ Position set successfully
```

#### Heart Monitor (Monitor tętna)

```
--- Heart Monitor Control: heart_monitor_101 ---
1. Get Current Heart Rate
2. Get Heart Rate History
Choose action: 2

Number of readings to retrieve: 5
Heart Rate History (5 readings):
  2026-04-26T17:00:00 - 75 BPM
  2026-04-26T17:00:05 - 78 BPM
  2026-04-26T17:00:10 - 76 BPM
  ...
```

#### Orthopedic Bed (Łóżko ortopedyczne)

```
--- Orthopedic Bed Control: ortho_bed_201 ---
1. Set Position
2. Get Position
3. Set Traction
Choose action: 3

Traction force (0-15 kg): 10
✓ Traction set to 10.0 kg
```

#### Room Manager (Zarządzanie salą)

```
--- Room Manager Control: room_manager_100 ---
1. Set Light
2. Set Temperature
3. Get Room Environment
Choose action: 1

Turn lights on? (true/false): true
Brightness (0-100): 80
✓ Lights on, brightness: 80%
```

## ✨ Funkcjonalności

### Wymagania podstawowe (12 pkt)

✅ **Bogate interfejsy IDL:**
- Struktury: `BedPosition`, `PatientWeight`, `HeartRateEntry`, `OxygenReading`, `RoomEnvironment`
- Sekwencje: `repeated HeartRateEntry` (historia tętna)
- Wyjątki: `ErrorResponse` z kodami błędów

✅ **Hierarchia typów:**
- Baza `Bed` → podtypy `ICUBed`, `OrthoBed`
- Baza `PatientMonitor` → podtypy `HeartMonitor`, `OxygenMonitor`
- `RoomManager` jako osobny typ

✅ **Architektura rozproszona:**
- 2 instancje serwerów (parter i pierwsze piętro)
- 14 instancji urządzeń łącznie
- Komunikacja przez sieć Docker

✅ **Obsługa wyjątków:**
- Walidacja parametrów (kąty, wysokość, siła wyciągu)
- Obsługa błędów przeciążenia (OVERLOAD_ERROR)
- Błędy urządzeń nieznalezionych

✅ **Efektywna komunikacja:**
- Minimalizacja liczby wywołań RPC
- Grupowanie danych w strukturach
- Wykorzystanie gRPC streaming dla historii

✅ **Klient bez restartu:**
- Interaktywne menu konsolowe
- Przełączanie między urządzeniami
- Obsługa wszystkich typów urządzeń

✅ **Discovery service:**
- Listowanie dostępnych urządzeń
- Filtrowanie po typie
- Informacje o lokalizacji i statusie

### Funkcjonalności dodatkowe (+2 pkt)

✅ **Wielowątkowość serwera:**
- ThreadPoolExecutor z 10 wątkami
- Thread-safe operacje na urządzeniach (Lock)
- Równoczesna obsługa wielu klientów

✅ **Konteneryzacja Docker:**
- Osobne Dockerfile dla serwera i klienta
- Docker Compose z 3 usługami
- Automatyczna konfiguracja sieci
- Health checks dla serwerów

## 🎯 Decyzje projektowe

### 1. Osobne serwisy dla podtypów

Zamiast jednego serwisu `BedService`, utworzono osobne serwisy `ICUBedService` i `OrthoBedService`. Pozwala to na:
- Lepszą separację funkcjonalności
- Łatwiejszą rozbudowę
- Zgodność z zasadą Single Responsibility

### 2. Rejestr urządzeń (DeviceRegistry)

Centralny rejestr zarządza wszystkimi urządzeniami:
- Thread-safe dostęp
- Łatwe wyszukiwanie po ID
- Wsparcie dla discovery service

### 3. Struktury zamiast prostych typów

Używanie struktur (np. `BedPosition`) zamiast osobnych parametrów:
- Mniej wywołań RPC
- Atomowe operacje
- Łatwiejsza rozbudowa

### 4. Historia jako sekwencja

Historia tętna jako `repeated HeartRateEntry`:
- Efektywny transfer danych
- Możliwość analizy trendów
- Demonstracja użycia sekwencji

## 🐛 Rozwiązywanie problemów

### Serwery nie startują

```bash
# Sprawdź logi
docker-compose logs server_ground_floor
docker-compose logs server_first_floor

# Zrestartuj kontenery
docker-compose restart
```

### Klient nie może się połączyć

```bash
# Sprawdź czy serwery działają
docker-compose ps

# Sprawdź sieć
docker network inspect hospital_network
```

### Błędy kompilacji Java

```bash
# Wyczyść cache Maven
cd client
mvn clean

# Przebuduj
mvn package
```

### Błędy generowania proto (Python)

```bash
cd server
chmod +x generate_proto.sh
./generate_proto.sh
```

## 📝 Notatki

- System używa **plaintext** gRPC (bez TLS) dla uproszczenia demonstracji
- Dane urządzeń są **symulowane** - nie ma rzeczywistych urządzeń medycznych
- Wagi pacjentów i odczyty są **generowane losowo** dla demonstracji
- System jest **thread-safe** i obsługuje równoczesnych klientów

## 👨‍💻 Autor

Filip Malejki - Zadanie A1 - Systemy Rozproszone

## 📄 Licencja

Projekt edukacyjny - AGH UST 2026