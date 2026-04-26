# Quick Start Guide - Intelligent Hospital System

## Prerequisites
- Docker and Docker Compose installed
- No other services running on ports 50051

## Starting the System

### 1. Build All Services
```bash
cd inteligent_hospital
docker-compose build
```

### 2. Start the Servers
```bash
docker-compose up -d server_ground_floor server_first_floor
```

### 3. Verify Servers Are Running
```bash
docker-compose logs server_ground_floor server_first_floor
```

You should see:
- **Ground Floor Server**: 8 devices registered
- **First Floor Server**: 7 devices registered
- **Total**: 15 devices across 2 distributed servers

### 4. Run the Interactive Client
```bash
docker-compose run --rm client
```

## Using the Client

The client provides an interactive menu to control all hospital devices:

### Main Menu Options:
1. **List all devices** - Shows all 15 devices from both servers
2. **Control ICU Bed** - Adjust bed position and get patient weight
3. **Control Orthopedic Bed** - Adjust bed position with traction control
4. **Control Heart Monitor** - View heart rate and history
5. **Control Oxygen Monitor** - Check oxygen saturation levels
6. **Control Room Manager** - Adjust lighting and temperature
7. **Exit**

### Example Workflow:

1. **List devices** to see all available equipment
2. **Select a device type** (e.g., ICU Bed)
3. **Choose specific device** (e.g., icu_bed_101 from Ground Floor)
4. **Perform operations**:
   - Set bed position (head angle, leg angle, height)
   - Get patient weight (for ICU beds)
   - View heart rate history (for monitors)
   - Adjust room environment (for room managers)

### Device Distribution:

**Ground Floor (8 devices):**
- 3 ICU Beds (icu_bed_101, 102, 103)
- 2 Heart Monitors (heart_monitor_101, 102)
- 2 Oxygen Monitors (oxy_monitor_101, 102)
- 1 Room Manager (room_manager_100)

**First Floor (7 devices):**
- 2 Orthopedic Beds (ortho_bed_201, 202)
- 1 ICU Bed (icu_bed_201)
- 1 Heart Monitor (heart_monitor_201)
- 1 Oxygen Monitor (oxy_monitor_201)
- 2 Room Managers (room_manager_201, 202)

## Stopping the System

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Troubleshooting

### Port Already in Use
```bash
# Check what's using port 50051
lsof -i :50051

# Kill the process or change ports in docker-compose.yml
```

### Client Can't Connect
```bash
# Verify servers are running
docker-compose ps

# Check server logs
docker-compose logs server_ground_floor
docker-compose logs server_first_floor

# Restart servers
docker-compose restart server_ground_floor server_first_floor
```

### Rebuild After Code Changes
```bash
# Rebuild specific service
docker-compose build client

# Rebuild all services
docker-compose build --no-cache
```

## Demo Script for Presentation

```bash
# 1. Start servers
docker-compose up -d server_ground_floor server_first_floor

# 2. Show server logs (15 devices total)
docker-compose logs server_ground_floor server_first_floor

# 3. Run client
docker-compose run --rm client

# In client:
# - Option 1: List all devices (shows distributed architecture)
# - Option 2: Control ICU bed (demonstrate structures)
# - Option 4: View heart monitor history (demonstrate sequences)
# - Option 3: Try orthopedic bed with overload (demonstrate exceptions)
# - Option 6: Adjust room environment (demonstrate complex operations)

# 4. Clean up
docker-compose down
```

## Key Features Demonstrated

✅ **Distributed Architecture**: 2 server processes, 15 device instances  
✅ **gRPC Middleware**: Efficient binary protocol  
✅ **Rich IDL**: Structures (BedPosition, PatientWeight), Sequences (heart rate history), Enums  
✅ **Exception Handling**: Overload errors, invalid operations  
✅ **Multi-language**: Python server, Java client  
✅ **Docker Containerization**: Easy deployment and demonstration  
✅ **Device Inheritance**: Base types (Bed, Monitor) with specialized subtypes  
✅ **Thread Safety**: Concurrent access to devices  
✅ **Interactive Control**: No restart needed to switch devices