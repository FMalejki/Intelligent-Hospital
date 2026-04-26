# Running Intelligent Hospital System Locally (Without Docker)

This guide explains how to run the system locally without Docker, which avoids DNS resolution issues.

## Prerequisites

- Python 3.8+
- Java 11+
- Maven 3.6+

## Step 1: Install Python Dependencies

```bash
cd inteligent_hospital/server
pip install -r requirements.txt
```

## Step 2: Generate Python gRPC Code

```bash
cd inteligent_hospital/server
python -m grpc_tools.protoc -I../. --python_out=. --grpc_python_out=. ../hospital.proto
```

## Step 3: Start Ground Floor Server

Open a terminal and run:

```bash
cd inteligent_hospital/server
python server.py --floor ground --port 50051
```

You should see:
```
============================================================
Hospital Server - GROUND FLOOR
============================================================
Server started on port 50051
Devices available: 8
```

## Step 4: Start First Floor Server

Open another terminal and run:

```bash
cd inteligent_hospital/server
python server.py --floor first --port 50052
```

You should see:
```
============================================================
Hospital Server - FIRST FLOOR
============================================================
Server started on port 50052
Devices available: 7
```

## Step 5: Build Java Client

Open a third terminal:

```bash
cd inteligent_hospital

# Generate Java code from proto
mkdir -p client/src/main/java
protoc --java_out=client/src/main/java \
       --grpc-java_out=client/src/main/java \
       --plugin=protoc-gen-grpc-java=/path/to/protoc-gen-grpc-java \
       hospital.proto

# Build with Maven
cd client
mvn clean package
```

## Step 6: Run Java Client

```bash
cd inteligent_hospital/client
java -jar target/intelligent-hospital-client-1.0-SNAPSHOT-jar-with-dependencies.jar
```

The client will connect to both servers at `localhost:50051` and `localhost:50052`.

## Using the Client

Once connected, you'll see a menu:

```
============================================================
INTELLIGENT HOSPITAL MANAGEMENT SYSTEM
============================================================

Main Menu:
1. List all devices
2. Control ICU Bed
3. Control Orthopedic Bed
4. Monitor Heart Rate
5. Monitor Oxygen Level
6. Manage Room
0. Exit

Enter your choice:
```

### Example Operations

**List all devices:**
- Choose option 1
- See all 15 devices across both floors

**Control ICU Bed:**
- Choose option 2
- Enter device ID (e.g., `icu_bed_101`)
- Choose operation (set position or get patient weight)

**Monitor Heart Rate:**
- Choose option 4
- Enter device ID (e.g., `heart_monitor_101`)
- View current rate or historical data

## Troubleshooting

### Port Already in Use

If you get "Address already in use" error:
```bash
# Find process using the port
lsof -i :50051
# Kill it
kill -9 <PID>
```

### Python Module Not Found

```bash
pip install --upgrade grpcio grpcio-tools protobuf
```

### Java Compilation Errors

Make sure you have Java 11:
```bash
java -version
# Should show version 11 or higher
```

## Stopping the System

1. Press Ctrl+C in the client terminal
2. Press Ctrl+C in both server terminals

## Next Steps

Once you verify the system works locally, you can try the Docker setup again or use this local setup for demonstration.