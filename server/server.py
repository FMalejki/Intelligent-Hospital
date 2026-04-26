"""
Main server implementation for the Intelligent Hospital system.
Supports running multiple server instances with different device sets.
"""

import grpc
from concurrent import futures
import sys
import os
import argparse
import time
import signal

# Add the generated proto files to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'generated'))

import hospital_pb2_grpc
from devices import (
    DeviceRegistry, ICUBed, OrthoBed, HeartMonitor, 
    OxygenMonitor, RoomManager
)
from services import (
    ICUBedServiceImpl, OrthoBedServiceImpl,
    HeartMonitorServiceImpl, OxygenMonitorServiceImpl,
    RoomManagerServiceImpl, DeviceDiscoveryServiceImpl
)


def create_ground_floor_devices(registry: DeviceRegistry):
    """Create devices for ground floor (Emergency and ICU)"""
    print("Initializing Ground Floor devices...")
    
    # ICU Beds (3 instances)
    icu_bed_1 = ICUBed("icu_bed_101", "Ground Floor - ICU Room 101")
    icu_bed_1.set_patient_weight(72.5)
    registry.register_device(icu_bed_1)
    
    icu_bed_2 = ICUBed("icu_bed_102", "Ground Floor - ICU Room 102")
    icu_bed_2.set_patient_weight(85.3)
    registry.register_device(icu_bed_2)
    
    icu_bed_3 = ICUBed("icu_bed_103", "Ground Floor - ICU Room 103")
    icu_bed_3.set_patient_weight(68.0)
    registry.register_device(icu_bed_3)
    
    # Heart Monitors (2 instances)
    heart_monitor_1 = HeartMonitor("heart_monitor_101", "Ground Floor - ICU Room 101")
    registry.register_device(heart_monitor_1)
    
    heart_monitor_2 = HeartMonitor("heart_monitor_102", "Ground Floor - ICU Room 102")
    registry.register_device(heart_monitor_2)
    
    # Oxygen Monitors (2 instances)
    oxy_monitor_1 = OxygenMonitor("oxy_monitor_101", "Ground Floor - ICU Room 101")
    registry.register_device(oxy_monitor_1)
    
    oxy_monitor_2 = OxygenMonitor("oxy_monitor_102", "Ground Floor - Emergency Room")
    registry.register_device(oxy_monitor_2)
    
    # Room Manager (1 instance)
    room_manager_1 = RoomManager("room_manager_100", "Ground Floor - ICU Control")
    registry.register_device(room_manager_1)
    
    print(f"Ground Floor: Registered {len(registry.list_devices())} devices")


def create_first_floor_devices(registry: DeviceRegistry):
    """Create devices for first floor (Orthopedics and General Care)"""
    print("Initializing First Floor devices...")
    
    # Orthopedic Beds (2 instances)
    ortho_bed_1 = OrthoBed("ortho_bed_201", "First Floor - Orthopedics Room 201")
    registry.register_device(ortho_bed_1)
    
    ortho_bed_2 = OrthoBed("ortho_bed_202", "First Floor - Orthopedics Room 202")
    registry.register_device(ortho_bed_2)
    
    # ICU Bed (1 instance for post-op)
    icu_bed_4 = ICUBed("icu_bed_201", "First Floor - Post-Op Room 201")
    icu_bed_4.set_patient_weight(78.2)
    registry.register_device(icu_bed_4)
    
    # Heart Monitor (1 instance)
    heart_monitor_3 = HeartMonitor("heart_monitor_201", "First Floor - Post-Op Room 201")
    registry.register_device(heart_monitor_3)
    
    # Oxygen Monitor (1 instance)
    oxy_monitor_3 = OxygenMonitor("oxy_monitor_201", "First Floor - Recovery Room")
    registry.register_device(oxy_monitor_3)
    
    # Room Managers (2 instances)
    room_manager_2 = RoomManager("room_manager_201", "First Floor - Orthopedics Control")
    registry.register_device(room_manager_2)
    
    room_manager_3 = RoomManager("room_manager_202", "First Floor - Recovery Control")
    registry.register_device(room_manager_3)
    
    print(f"First Floor: Registered {len(registry.list_devices())} devices")


def serve(port: int, floor: str):
    """Start the gRPC server"""
    # Create device registry
    registry = DeviceRegistry()
    
    # Initialize devices based on floor
    if floor == "ground":
        create_ground_floor_devices(registry)
    elif floor == "first":
        create_first_floor_devices(registry)
    else:
        print(f"Unknown floor: {floor}")
        return
    
    # Create gRPC server with thread pool
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        options=[
            ('grpc.max_send_message_length', 50 * 1024 * 1024),
            ('grpc.max_receive_message_length', 50 * 1024 * 1024),
        ]
    )
    
    # Add services to server
    hospital_pb2_grpc.add_ICUBedServiceServicer_to_server(
        ICUBedServiceImpl(registry), server
    )
    hospital_pb2_grpc.add_OrthoBedServiceServicer_to_server(
        OrthoBedServiceImpl(registry), server
    )
    hospital_pb2_grpc.add_HeartMonitorServiceServicer_to_server(
        HeartMonitorServiceImpl(registry), server
    )
    hospital_pb2_grpc.add_OxygenMonitorServiceServicer_to_server(
        OxygenMonitorServiceImpl(registry), server
    )
    hospital_pb2_grpc.add_RoomManagerServiceServicer_to_server(
        RoomManagerServiceImpl(registry), server
    )
    hospital_pb2_grpc.add_DeviceDiscoveryServiceServicer_to_server(
        DeviceDiscoveryServiceImpl(registry), server
    )
    
    # Start server
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    
    print(f"\n{'='*60}")
    print(f"Hospital Server - {floor.upper()} FLOOR")
    print(f"{'='*60}")
    print(f"Server started on port {port}")
    print(f"Devices available: {len(registry.list_devices())}")
    print(f"{'='*60}\n")
    
    # Print device list
    print("Available devices:")
    for device in registry.list_devices():
        print(f"  - {device['device_id']:25} | {device['device_type']:20} | {device['location']}")
    print()
    
    # Handle graceful shutdown
    def signal_handler(sig, frame):
        print("\nShutting down server...")
        server.stop(0)
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Keep server running
    try:
        while True:
            time.sleep(86400)  # Sleep for a day
    except KeyboardInterrupt:
        server.stop(0)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Intelligent Hospital gRPC Server')
    parser.add_argument(
        '--port',
        type=int,
        default=50051,
        help='Port to listen on (default: 50051)'
    )
    parser.add_argument(
        '--floor',
        type=str,
        choices=['ground', 'first'],
        required=True,
        help='Floor to serve (ground or first)'
    )
    
    args = parser.parse_args()
    
    print(f"Starting Intelligent Hospital Server...")
    print(f"Floor: {args.floor}")
    print(f"Port: {args.port}")
    
    serve(args.port, args.floor)


if __name__ == '__main__':
    main()

# Made with Bob
