package hospital.client;

import hospital.*;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.StatusRuntimeException;

import java.util.*;
import java.util.concurrent.TimeUnit;

/**
 * Interactive Java client for the Intelligent Hospital system.
 * Provides a console-based interface to control all hospital devices.
 */
public class HospitalClient {
    
    private final Map<String, ManagedChannel> channels = new HashMap<>();
    private final Map<String, DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub> discoveryStubs = new HashMap<>();
    private final Scanner scanner = new Scanner(System.in);
    
    // Service stubs for different device types - per server
    private final Map<String, ICUBedServiceGrpc.ICUBedServiceBlockingStub> icuBedStubs = new HashMap<>();
    private final Map<String, OrthoBedServiceGrpc.OrthoBedServiceBlockingStub> orthoBedStubs = new HashMap<>();
    private final Map<String, HeartMonitorServiceGrpc.HeartMonitorServiceBlockingStub> heartMonitorStubs = new HashMap<>();
    private final Map<String, OxygenMonitorServiceGrpc.OxygenMonitorServiceBlockingStub> oxygenMonitorStubs = new HashMap<>();
    private final Map<String, RoomManagerServiceGrpc.RoomManagerServiceBlockingStub> roomManagerStubs = new HashMap<>();
    
    // Device to server mapping
    private final Map<String, String> deviceToServer = new HashMap<>();
    
    public HospitalClient() {
        // Constructor
    }
    
    /**
     * Connect to a server
     */
    public void connectToServer(String name, String host, int port) {
        System.out.println("Connecting to " + name + " at " + host + ":" + port + "...");
        
        // Simple forAddress approach - should work with Docker DNS
        ManagedChannel channel = ManagedChannelBuilder
            .forAddress(host, port)
            .usePlaintext()
            .build();
        
        channels.put(name, channel);
        
        // Create stubs for all services for this specific server
        icuBedStubs.put(name, ICUBedServiceGrpc.newBlockingStub(channel));
        orthoBedStubs.put(name, OrthoBedServiceGrpc.newBlockingStub(channel));
        heartMonitorStubs.put(name, HeartMonitorServiceGrpc.newBlockingStub(channel));
        oxygenMonitorStubs.put(name, OxygenMonitorServiceGrpc.newBlockingStub(channel));
        roomManagerStubs.put(name, RoomManagerServiceGrpc.newBlockingStub(channel));
        
        // Create discovery stub for this server
        discoveryStubs.put(name, DeviceDiscoveryServiceGrpc.newBlockingStub(channel));
        
        System.out.println("✓ Connected to " + name);
    }
    
    /**
     * Shutdown all connections
     */
    public void shutdown() throws InterruptedException {
        for (ManagedChannel channel : channels.values()) {
            channel.shutdown().awaitTermination(5, TimeUnit.SECONDS);
        }
    }
    
    /**
     * List all devices from all connected servers
     */
    public void listAllDevices() {
        System.out.println("\n" + "=".repeat(80));
        System.out.println("AVAILABLE DEVICES");
        System.out.println("=".repeat(80));
        
        // Clear and rebuild device-to-server mapping
        deviceToServer.clear();
        
        for (Map.Entry<String, DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub> entry :
             discoveryStubs.entrySet()) {
            
            String serverName = entry.getKey();
            DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub stub = entry.getValue();
            
            try {
                Hospital.ListDevicesRequest request = Hospital.ListDevicesRequest.newBuilder().build();
                Hospital.ListDevicesResponse response = stub.listDevices(request);
                
                System.out.println("\n" + serverName + ":");
                System.out.println("-".repeat(80));
                
                for (Hospital.DeviceInfo device : response.getDevicesList()) {
                    // Map device ID to server name
                    deviceToServer.put(device.getDeviceId(), serverName);
                    
                    System.out.printf("  %-25s | %-20s | %s\n",
                        device.getDeviceId(),
                        device.getDeviceType(),
                        device.getLocation()
                    );
                }
            } catch (StatusRuntimeException e) {
                System.err.println("Error listing devices from " + serverName + ": " + e.getStatus());
            }
        }
        System.out.println("=".repeat(80) + "\n");
    }
    
    /**
     * Find which server has a device
     */
    private String findServerForDevice(String deviceId) {
        // If we already know, return it
        if (deviceToServer.containsKey(deviceId)) {
            return deviceToServer.get(deviceId);
        }
        
        // Otherwise, query all servers
        for (Map.Entry<String, DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub> entry :
             discoveryStubs.entrySet()) {
            
            String serverName = entry.getKey();
            DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub stub = entry.getValue();
            
            try {
                Hospital.ListDevicesRequest request = Hospital.ListDevicesRequest.newBuilder().build();
                Hospital.ListDevicesResponse response = stub.listDevices(request);
                
                for (Hospital.DeviceInfo device : response.getDevicesList()) {
                    deviceToServer.put(device.getDeviceId(), serverName);
                    if (device.getDeviceId().equals(deviceId)) {
                        return serverName;
                    }
                }
            } catch (StatusRuntimeException e) {
                // Continue to next server
            }
        }
        
        return null; // Device not found
    }
    
    /**
     * Control ICU Bed
     */
    public void controlICUBed(String deviceId) {
        // Find which server has this device
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Error: ICU bed " + deviceId + " not found");
            return;
        }
        
        ICUBedServiceGrpc.ICUBedServiceBlockingStub stub = icuBedStubs.get(serverName);
        
        System.out.println("\n--- ICU Bed Control: " + deviceId + " ---");
        System.out.println("1. Set Position");
        System.out.println("2. Get Position");
        System.out.println("3. Get Patient Weight");
        System.out.print("Choose action: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine(); // consume newline
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Head angle (0-90): ");
                    int headAngle = scanner.nextInt();
                    System.out.print("Leg angle (0-45): ");
                    int legAngle = scanner.nextInt();
                    System.out.print("Height (50-100 cm): ");
                    int height = scanner.nextInt();
                    scanner.nextLine();
                    
                    Hospital.BedPosition position = Hospital.BedPosition.newBuilder()
                        .setHeadAngle(headAngle)
                        .setLegAngle(legAngle)
                        .setHeight(height)
                        .build();
                    
                    Hospital.SetPositionRequest setPosReq = Hospital.SetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setPosition(position)
                        .build();
                    
                    Hospital.SetPositionResponse setPosResp = stub.setPosition(setPosReq);
                    
                    if (setPosResp.getSuccess()) {
                        System.out.println("✓ " + setPosResp.getMessage());
                    } else {
                        System.out.println("✗ Error: " + setPosResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    Hospital.GetPositionRequest getPosReq = Hospital.GetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPositionResponse getPosResp = stub.getPosition(getPosReq);
                    
                    if (getPosResp.hasError()) {
                        System.out.println("✗ Error: " + getPosResp.getError().getMessage());
                    } else {
                        Hospital.BedPosition pos = getPosResp.getPosition();
                        System.out.println("Current Position:");
                        System.out.println("  Head angle: " + pos.getHeadAngle() + "°");
                        System.out.println("  Leg angle: " + pos.getLegAngle() + "°");
                        System.out.println("  Height: " + pos.getHeight() + " cm");
                    }
                    break;
                    
                case 3:
                    Hospital.GetPatientWeightRequest weightReq = Hospital.GetPatientWeightRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPatientWeightResponse weightResp = stub.getPatientWeight(weightReq);
                    
                    if (weightResp.hasError()) {
                        System.out.println("✗ Error: " + weightResp.getError().getMessage());
                    } else {
                        Hospital.PatientWeight weight = weightResp.getWeight();
                        System.out.println("Patient Weight:");
                        System.out.println("  Weight: " + weight.getWeightKg() + " kg");
                        System.out.println("  Status: " + weight.getMeasurementStatus());
                        System.out.println("  Timestamp: " + weight.getTimestamp());
                    }
                    break;
                    
                default:
                    System.out.println("Invalid choice");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("RPC failed: " + e.getStatus());
        }
    }
    
    /**
     * Control Orthopedic Bed
     */
    public void controlOrthoBed(String deviceId) {
        // Find which server has this device
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Error: Orthopedic bed " + deviceId + " not found");
            return;
        }
        
        OrthoBedServiceGrpc.OrthoBedServiceBlockingStub stub = orthoBedStubs.get(serverName);
        
        System.out.println("\n--- Orthopedic Bed Control: " + deviceId + " ---");
        System.out.println("1. Set Position");
        System.out.println("2. Get Position");
        System.out.println("3. Set Traction");
        System.out.print("Choose action: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Head angle (0-90): ");
                    int headAngle = scanner.nextInt();
                    System.out.print("Leg angle (0-45): ");
                    int legAngle = scanner.nextInt();
                    System.out.print("Height (50-100 cm): ");
                    int height = scanner.nextInt();
                    scanner.nextLine();
                    
                    Hospital.BedPosition position = Hospital.BedPosition.newBuilder()
                        .setHeadAngle(headAngle)
                        .setLegAngle(legAngle)
                        .setHeight(height)
                        .build();
                    
                    Hospital.SetPositionRequest setPosReq = Hospital.SetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setPosition(position)
                        .build();
                    
                    Hospital.SetPositionResponse setPosResp = stub.setPosition(setPosReq);
                    
                    if (setPosResp.getSuccess()) {
                        System.out.println("✓ " + setPosResp.getMessage());
                    } else {
                        System.out.println("✗ Error: " + setPosResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    Hospital.GetPositionRequest getPosReq = Hospital.GetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPositionResponse getPosResp = stub.getPosition(getPosReq);
                    
                    if (getPosResp.hasError()) {
                        System.out.println("✗ Error: " + getPosResp.getError().getMessage());
                    } else {
                        Hospital.BedPosition pos = getPosResp.getPosition();
                        System.out.println("Current Position:");
                        System.out.println("  Head angle: " + pos.getHeadAngle() + "°");
                        System.out.println("  Leg angle: " + pos.getLegAngle() + "°");
                        System.out.println("  Height: " + pos.getHeight() + " cm");
                    }
                    break;
                    
                case 3:
                    System.out.print("Traction force (0-15 kg): ");
                    double force = scanner.nextDouble();
                    scanner.nextLine();
                    
                    Hospital.SetTractionRequest tractionReq = Hospital.SetTractionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setTractionForce(force)
                        .build();
                    
                    Hospital.SetTractionResponse tractionResp = stub.setTraction(tractionReq);
                    
                    if (tractionResp.getSuccess()) {
                        System.out.println("✓ " + tractionResp.getMessage());
                    } else {
                        System.out.println("✗ Error: " + tractionResp.getError().getMessage());
                    }
                    break;
                    
                default:
                    System.out.println("Invalid choice");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("RPC failed: " + e.getStatus());
        }
    }
    
    /**
     * Control Heart Monitor
     */
    public void controlHeartMonitor(String deviceId) {
        // Find which server has this device
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Error: Heart monitor " + deviceId + " not found");
            return;
        }
        
        HeartMonitorServiceGrpc.HeartMonitorServiceBlockingStub stub = heartMonitorStubs.get(serverName);
        
        System.out.println("\n--- Heart Monitor Control: " + deviceId + " ---");
        System.out.println("1. Get Current Heart Rate");
        System.out.println("2. Get Heart Rate History");
        System.out.print("Choose action: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    Hospital.GetCurrentHeartRateRequest hrReq = Hospital.GetCurrentHeartRateRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetCurrentHeartRateResponse hrResp = stub.getCurrentHeartRate(hrReq);
                    
                    if (hrResp.hasError()) {
                        System.out.println("✗ Error: " + hrResp.getError().getMessage());
                    } else {
                        System.out.println("Current Heart Rate:");
                        System.out.println("  BPM: " + hrResp.getBpm());
                        System.out.println("  Status: " + hrResp.getStatus());
                    }
                    break;
                    
                case 2:
                    System.out.print("Number of readings to retrieve: ");
                    int n = scanner.nextInt();
                    scanner.nextLine();
                    
                    Hospital.GetHeartRateHistoryRequest histReq = Hospital.GetHeartRateHistoryRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setLastNReadings(n)
                        .build();
                    
                    Hospital.GetHeartRateHistoryResponse histResp = stub.getHeartRateHistory(histReq);
                    
                    if (histResp.hasError()) {
                        System.out.println("✗ Error: " + histResp.getError().getMessage());
                    } else {
                        System.out.println("Heart Rate History (" + histResp.getHistoryCount() + " readings):");
                        for (Hospital.HeartRateEntry entry : histResp.getHistoryList()) {
                            System.out.println("  " + entry.getTimestamp() + " - " + entry.getBpm() + " BPM");
                        }
                    }
                    break;
                    
                default:
                    System.out.println("Invalid choice");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("RPC failed: " + e.getStatus());
        }
    }
    
    /**
     * Control Oxygen Monitor
     */
    public void controlOxygenMonitor(String deviceId) {
        // Find which server has this device
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Error: Oxygen monitor " + deviceId + " not found");
            return;
        }
        
        OxygenMonitorServiceGrpc.OxygenMonitorServiceBlockingStub stub = oxygenMonitorStubs.get(serverName);
        
        System.out.println("\n--- Oxygen Monitor Control: " + deviceId + " ---");
        System.out.println("Getting oxygen saturation level...");
        
        try {
            Hospital.GetOxygenLevelRequest oxyReq = Hospital.GetOxygenLevelRequest.newBuilder()
                .setDeviceId(deviceId)
                .build();
            
            Hospital.GetOxygenLevelResponse oxyResp = stub.getOxygenLevel(oxyReq);
            
            if (oxyResp.hasError()) {
                System.out.println("✗ Error: " + oxyResp.getError().getMessage());
            } else {
                Hospital.OxygenReading reading = oxyResp.getReading();
                System.out.println("Oxygen Saturation:");
                System.out.println("  SpO2: " + reading.getSpo2Percentage() + "%");
                System.out.println("  Pulse Rate: " + reading.getPulseRate() + " BPM");
                System.out.println("  Quality: " + reading.getQuality());
                System.out.println("  Timestamp: " + reading.getTimestamp());
            }
        } catch (StatusRuntimeException e) {
            System.err.println("RPC failed: " + e.getStatus());
        }
    }
    
    /**
     * Control Room Manager
     */
    public void controlRoomManager(String deviceId) {
        // Find which server has this device
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Error: Room manager " + deviceId + " not found");
            return;
        }
        
        RoomManagerServiceGrpc.RoomManagerServiceBlockingStub stub = roomManagerStubs.get(serverName);
        
        System.out.println("\n--- Room Manager Control: " + deviceId + " ---");
        System.out.println("1. Set Light");
        System.out.println("2. Set Temperature");
        System.out.println("3. Get Room Environment");
        System.out.print("Choose action: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Turn lights on? (true/false): ");
                    boolean on = scanner.nextBoolean();
                    System.out.print("Brightness (0-100): ");
                    int brightness = scanner.nextInt();
                    scanner.nextLine();
                    
                    Hospital.SetLightRequest lightReq = Hospital.SetLightRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setOn(on)
                        .setBrightness(brightness)
                        .build();
                    
                    Hospital.SetLightResponse lightResp = stub.setLight(lightReq);
                    
                    if (lightResp.getSuccess()) {
                        System.out.println("✓ " + lightResp.getMessage());
                    } else {
                        System.out.println("✗ Error: " + lightResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    System.out.print("Target temperature (18-28°C): ");
                    double temp = scanner.nextDouble();
                    scanner.nextLine();
                    
                    Hospital.SetTemperatureRequest tempReq = Hospital.SetTemperatureRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setTargetCelsius(temp)
                        .build();
                    
                    Hospital.SetTemperatureResponse tempResp = stub.setTemperature(tempReq);
                    
                    if (tempResp.getSuccess()) {
                        System.out.println("✓ " + tempResp.getMessage());
                    } else {
                        System.out.println("✗ Error: " + tempResp.getError().getMessage());
                    }
                    break;
                    
                case 3:
                    Hospital.GetRoomEnvironmentRequest envReq = Hospital.GetRoomEnvironmentRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetRoomEnvironmentResponse envResp = stub.getRoomEnvironment(envReq);
                    
                    if (envResp.hasError()) {
                        System.out.println("✗ Error: " + envResp.getError().getMessage());
                    } else {
                        Hospital.RoomEnvironment env = envResp.getEnvironment();
                        System.out.println("Room Environment:");
                        System.out.println("  Temperature: " + env.getTemperatureCelsius() + "°C");
                        System.out.println("  Lights: " + (env.getLightsOn() ? "ON" : "OFF"));
                        System.out.println("  Light Level: " + env.getLightLevel() + "%");
                    }
                    break;
                    
                default:
                    System.out.println("Invalid choice");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("RPC failed: " + e.getStatus());
        }
    }
    
    /**
     * Main interactive menu
     */
    public void run() {
        System.out.println("\n" + "=".repeat(80));
        System.out.println("INTELLIGENT HOSPITAL CONTROL SYSTEM");
        System.out.println("=".repeat(80));
        
        while (true) {
            System.out.println("\nMain Menu:");
            System.out.println("1. List all devices");
            System.out.println("2. Control device");
            System.out.println("0. Exit");
            System.out.print("Choose option: ");
            
            int choice = scanner.nextInt();
            scanner.nextLine();
            
            switch (choice) {
                case 1:
                    listAllDevices();
                    break;
                    
                case 2:
                    System.out.print("Enter device ID: ");
                    String deviceId = scanner.nextLine();
                    
                    System.out.println("\nDevice Type:");
                    System.out.println("1. ICU Bed");
                    System.out.println("2. Orthopedic Bed");
                    System.out.println("3. Heart Monitor");
                    System.out.println("4. Oxygen Monitor");
                    System.out.println("5. Room Manager");
                    System.out.print("Choose device type: ");
                    
                    int deviceType = scanner.nextInt();
                    scanner.nextLine();
                    
                    switch (deviceType) {
                        case 1:
                            controlICUBed(deviceId);
                            break;
                        case 2:
                            controlOrthoBed(deviceId);
                            break;
                        case 3:
                            controlHeartMonitor(deviceId);
                            break;
                        case 4:
                            controlOxygenMonitor(deviceId);
                            break;
                        case 5:
                            controlRoomManager(deviceId);
                            break;
                        default:
                            System.out.println("Invalid device type");
                    }
                    break;
                    
                case 0:
                    System.out.println("Exiting...");
                    return;
                    
                default:
                    System.out.println("Invalid option");
            }
        }
    }
    
    /**
     * Main method
     */
    public static void main(String[] args) {
        HospitalClient client = new HospitalClient();
        
        // Parse command line arguments for server addresses
        String groundFloorHost = "localhost";
        int groundFloorPort = 50051;
        String firstFloorHost = "localhost";
        int firstFloorPort = 50052;
        
        // Check for environment variables (for Docker)
        String envGroundHost = System.getenv("GROUND_FLOOR_HOST");
        String envGroundPort = System.getenv("GROUND_FLOOR_PORT");
        String envFirstHost = System.getenv("FIRST_FLOOR_HOST");
        String envFirstPort = System.getenv("FIRST_FLOOR_PORT");
        
        if (envGroundHost != null) groundFloorHost = envGroundHost;
        if (envGroundPort != null) groundFloorPort = Integer.parseInt(envGroundPort);
        if (envFirstHost != null) firstFloorHost = envFirstHost;
        if (envFirstPort != null) firstFloorPort = Integer.parseInt(envFirstPort);
        
        // Connect to servers
        client.connectToServer("Ground Floor", groundFloorHost, groundFloorPort);
        client.connectToServer("First Floor", firstFloorHost, firstFloorPort);
        
        try {
            // Run interactive client
            client.run();
        } finally {
            try {
                client.shutdown();
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }
}

// Made with Bob
