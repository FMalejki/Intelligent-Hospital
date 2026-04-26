# How to Use the Intelligent Hospital System in Docker

## Quick Start

### 1. Start the System

```bash
cd inteligent_hospital
docker-compose up -d
```

This starts all services in detached mode (in background).

### 2. Attach to the Interactive Client

The client is running but you need to attach to it to interact:

```bash
docker attach hospital_client
```

Now you'll see the menu and can interact with it:

```
================================================================================
INTELLIGENT HOSPITAL CONTROL SYSTEM
================================================================================

Main Menu:
1. List all devices
2. Control device
0. Exit

Enter your choice:
```

### 3. Use the System

**List all devices:**
- Enter `1`
- You'll see all 15 devices across both floors

**Control a device:**
- Enter `2`
- Enter device ID (e.g., `icu_bed_101`)
- Choose operation from the submenu

**Example Session:**

```
Enter your choice: 1

================================================================================
AVAILABLE DEVICES
================================================================================

Ground Floor Server:
  - icu_bed_101 (ICUBed) - Ground Floor - ICU Room 101
  - icu_bed_102 (ICUBed) - Ground Floor - ICU Room 102
  - heart_monitor_101 (HeartMonitor) - Ground Floor - ICU Room 101
  ...

First Floor Server:
  - ortho_bed_201 (OrthoBed) - First Floor - Orthopedics Room 201
  - icu_bed_201 (ICUBed) - First Floor - Post-Op Room 201
  ...

Enter your choice: 2
Enter device ID: icu_bed_101

Device: icu_bed_101 (ICUBed)
1. Set bed position
2. Get patient weight
0. Back

Enter your choice: 1
Enter head angle (0-90): 45
Enter leg angle (0-45): 20
Enter height (80-120 cm): 100

✓ Bed position updated successfully!
```

### 4. Detach from Client (Without Stopping It)

Press: `Ctrl+P` then `Ctrl+Q`

This detaches from the container but leaves it running.

### 5. Stop the System

```bash
docker-compose down
```

## Alternative: Run Client in Foreground

If you want to see the client immediately when starting:

```bash
docker-compose up
```

This runs in foreground. Press `Ctrl+C` to stop all services.

## Troubleshooting

### "Cannot attach to container"

If you get an error when attaching:

```bash
# Restart the client container
docker-compose restart client

# Then attach
docker attach hospital_client
```

### Check if services are running

```bash
docker-compose ps
```

You should see:
```
NAME                          STATUS
hospital_client               Up
hospital_server_first_floor   Up (healthy)
hospital_server_ground_floor  Up (healthy)
```

### View server logs

```bash
# Ground floor server
docker-compose logs server-ground-floor

# First floor server
docker-compose logs server-first-floor
```

### Restart everything

```bash
docker-compose down
docker-compose up -d
docker attach hospital_client
```

## System Architecture

- **Ground Floor Server** (172.25.0.10:50051) - 8 devices
- **First Floor Server** (172.25.0.11:50051) - 7 devices  
- **Java Client** (172.25.0.20) - Interactive console

All containers communicate over a custom Docker bridge network with static IPs.

## Development Mode

To rebuild after code changes:

```bash
# Rebuild specific service
docker-compose build client

# Rebuild everything
docker-compose build

# Rebuild without cache
docker-compose build --no-cache

# Then restart
docker-compose up -d
docker attach hospital_client
```

## Demo for Class Presentation

```bash
# 1. Start system
cd inteligent_hospital
docker-compose up -d

# 2. Attach to client
docker attach hospital_client

# 3. Show all devices
Enter: 1

# 4. Control ICU bed
Enter: 2
Device ID: icu_bed_101
Operation: 1 (Set position)
Head: 45, Leg: 20, Height: 100

# 5. Check heart monitor history
Enter: 2
Device ID: heart_monitor_101
Operation: 2 (Get history)

# 6. Control room temperature
Enter: 2
Device ID: room_manager_100
Operation: 2 (Set temperature)
Temperature: 22

# 7. Exit
Enter: 0

# 8. Detach (Ctrl+P, Ctrl+Q) or stop
docker-compose down
```

## Notes

- The client container must be run with `-it` flags (stdin_open: true, tty: true in docker-compose.yml)
- Use `docker attach` to connect to the running interactive session
- Use `Ctrl+P, Ctrl+Q` to detach without stopping
- Use `Ctrl+C` or menu option `0` to exit and stop the client