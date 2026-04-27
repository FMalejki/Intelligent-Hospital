package hospital.client;

import hospital.*;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.StatusRuntimeException;

import java.util.*;
import java.util.concurrent.TimeUnit;

public class HospitalClient {
    
    private final Map<String, ManagedChannel> channels = new HashMap<>();
    private final Map<String, DeviceDiscoveryServiceGrpc.DeviceDiscoveryServiceBlockingStub> discoveryStubs = new HashMap<>();
    private final Scanner scanner = new Scanner(System.in);
    
    private final Map<String, ICUBedServiceGrpc.ICUBedServiceBlockingStub> icuBedStubs = new HashMap<>();
    private final Map<String, OrthoBedServiceGrpc.OrthoBedServiceBlockingStub> orthoBedStubs = new HashMap<>();
    private final Map<String, HeartMonitorServiceGrpc.HeartMonitorServiceBlockingStub> heartMonitorStubs = new HashMap<>();
    private final Map<String, OxygenMonitorServiceGrpc.OxygenMonitorServiceBlockingStub> oxygenMonitorStubs = new HashMap<>();
    private final Map<String, RoomManagerServiceGrpc.RoomManagerServiceBlockingStub> roomManagerStubs = new HashMap<>();
    
    private final Map<String, String> deviceToServer = new HashMap<>();
    
    public HospitalClient() {
    }
    
    public void connectToServer(String name, String host, int port) {
        System.out.println("Laczenie z " + name + " pod " + host + ":" + port + "...");
        
        ManagedChannel channel = ManagedChannelBuilder
            .forAddress(host, port)
            .usePlaintext()
            .build();
        
        channels.put(name, channel);
        
        icuBedStubs.put(name, ICUBedServiceGrpc.newBlockingStub(channel));
        orthoBedStubs.put(name, OrthoBedServiceGrpc.newBlockingStub(channel));
        heartMonitorStubs.put(name, HeartMonitorServiceGrpc.newBlockingStub(channel));
        oxygenMonitorStubs.put(name, OxygenMonitorServiceGrpc.newBlockingStub(channel));
        roomManagerStubs.put(name, RoomManagerServiceGrpc.newBlockingStub(channel));
        
        discoveryStubs.put(name, DeviceDiscoveryServiceGrpc.newBlockingStub(channel));
        
        System.out.println("✓ Polaczono z " + name);
    }
    
    public void shutdown() throws InterruptedException {
        for (ManagedChannel channel : channels.values()) {
            channel.shutdown().awaitTermination(5, TimeUnit.SECONDS);
        }
    }
    
    public void listAllDevices() {
        System.out.println("\n" + "=".repeat(80));
        System.out.println("DOSTEPNE URZADZENIA");
        System.out.println("=".repeat(80));
        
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
                    deviceToServer.put(device.getDeviceId(), serverName);
                    
                    System.out.printf("  %-25s | %-20s | %s\n",
                        device.getDeviceId(),
                        device.getDeviceType(),
                        device.getLocation()
                    );
                }
            } catch (StatusRuntimeException e) {
                System.err.println("Blad listowania urzadzen z " + serverName + ": " + e.getStatus());
            }
        }
        System.out.println("=".repeat(80) + "\n");
    }
    
    private String findServerForDevice(String deviceId) {
        if (deviceToServer.containsKey(deviceId)) {
            return deviceToServer.get(deviceId);
        }
        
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
            }
        }
        
        return null;
    }
    
    public void controlICUBed(String deviceId) {
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Blad: Lozko OIOM " + deviceId + " nie znalezione");
            return;
        }
        
        ICUBedServiceGrpc.ICUBedServiceBlockingStub stub = icuBedStubs.get(serverName);
        
        System.out.println("\n--- Sterowanie lozkiem OIOM: " + deviceId + " ---");
        System.out.println("1. Ustaw pozycje");
        System.out.println("2. Pobierz pozycje");
        System.out.println("3. Pobierz wage pacjenta");
        System.out.print("Wybierz akcje: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Kat glowy (0-90): ");
                    int headAngle = scanner.nextInt();
                    System.out.print("Kat nog (0-45): ");
                    int legAngle = scanner.nextInt();
                    System.out.print("Wysokosc (50-100 cm): ");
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
                        System.out.println("✗ Blad: " + setPosResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    Hospital.GetPositionRequest getPosReq = Hospital.GetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPositionResponse getPosResp = stub.getPosition(getPosReq);
                    
                    if (getPosResp.hasError()) {
                        System.out.println("✗ Blad: " + getPosResp.getError().getMessage());
                    } else {
                        Hospital.BedPosition pos = getPosResp.getPosition();
                        System.out.println("Aktualna pozycja:");
                        System.out.println("  Kat glowy: " + pos.getHeadAngle() + "°");
                        System.out.println("  Kat nog: " + pos.getLegAngle() + "°");
                        System.out.println("  Wysokosc: " + pos.getHeight() + " cm");
                    }
                    break;
                    
                case 3:
                    Hospital.GetPatientWeightRequest weightReq = Hospital.GetPatientWeightRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPatientWeightResponse weightResp = stub.getPatientWeight(weightReq);
                    
                    if (weightResp.hasError()) {
                        System.out.println("✗ Blad: " + weightResp.getError().getMessage());
                    } else {
                        Hospital.PatientWeight weight = weightResp.getWeight();
                        System.out.println("Waga pacjenta:");
                        System.out.println("  Waga: " + weight.getWeightKg() + " kg");
                        System.out.println("  Status: " + weight.getMeasurementStatus());
                        System.out.println("  Czas: " + weight.getTimestamp());
                    }
                    break;
                    
                default:
                    System.out.println("Nieprawidlowy wybor");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("Blad RPC: " + e.getStatus());
        }
    }
    
    public void controlOrthoBed(String deviceId) {
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Blad: Lozko ortopedyczne " + deviceId + " nie znalezione");
            return;
        }
        
        OrthoBedServiceGrpc.OrthoBedServiceBlockingStub stub = orthoBedStubs.get(serverName);
        
        System.out.println("\n--- Sterowanie lozkiem ortopedycznym: " + deviceId + " ---");
        System.out.println("1. Ustaw pozycje");
        System.out.println("2. Pobierz pozycje");
        System.out.println("3. Ustaw wyciag");
        System.out.print("Wybierz akcje: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Kat glowy (0-90): ");
                    int headAngle = scanner.nextInt();
                    System.out.print("Kat nog (0-45): ");
                    int legAngle = scanner.nextInt();
                    System.out.print("Wysokosc (50-100 cm): ");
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
                        System.out.println("✗ Blad: " + setPosResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    Hospital.GetPositionRequest getPosReq = Hospital.GetPositionRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetPositionResponse getPosResp = stub.getPosition(getPosReq);
                    
                    if (getPosResp.hasError()) {
                        System.out.println("✗ Blad: " + getPosResp.getError().getMessage());
                    } else {
                        Hospital.BedPosition pos = getPosResp.getPosition();
                        System.out.println("Aktualna pozycja:");
                        System.out.println("  Kat glowy: " + pos.getHeadAngle() + "°");
                        System.out.println("  Kat nog: " + pos.getLegAngle() + "°");
                        System.out.println("  Wysokosc: " + pos.getHeight() + " cm");
                    }
                    break;
                    
                case 3:
                    System.out.print("Sila wyciagu (0-15 kg): ");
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
                        System.out.println("✗ Blad: " + tractionResp.getError().getMessage());
                    }
                    break;
                    
                default:
                    System.out.println("Nieprawidlowy wybor");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("Blad RPC: " + e.getStatus());
        }
    }
    
    public void controlHeartMonitor(String deviceId) {
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Blad: Monitor serca " + deviceId + " nie znaleziony");
            return;
        }
        
        HeartMonitorServiceGrpc.HeartMonitorServiceBlockingStub stub = heartMonitorStubs.get(serverName);
        
        System.out.println("\n--- Sterowanie monitorem serca: " + deviceId + " ---");
        System.out.println("1. Pobierz aktualne tetno");
        System.out.println("2. Pobierz historie tetna");
        System.out.print("Wybierz akcje: ");
        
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
                        System.out.println("✗ Blad: " + hrResp.getError().getMessage());
                    } else {
                        System.out.println("Aktualne tetno:");
                        System.out.println("  BPM: " + hrResp.getBpm());
                        System.out.println("  Status: " + hrResp.getStatus());
                    }
                    break;
                    
                case 2:
                    System.out.print("Liczba odczytow do pobrania: ");
                    int n = scanner.nextInt();
                    scanner.nextLine();
                    
                    Hospital.GetHeartRateHistoryRequest histReq = Hospital.GetHeartRateHistoryRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .setLastNReadings(n)
                        .build();
                    
                    Hospital.GetHeartRateHistoryResponse histResp = stub.getHeartRateHistory(histReq);
                    
                    if (histResp.hasError()) {
                        System.out.println("✗ Blad: " + histResp.getError().getMessage());
                    } else {
                        System.out.println("Historia tetna (" + histResp.getHistoryCount() + " odczytow):");
                        for (Hospital.HeartRateEntry entry : histResp.getHistoryList()) {
                            System.out.println("  " + entry.getTimestamp() + " - " + entry.getBpm() + " BPM");
                        }
                    }
                    break;
                    
                default:
                    System.out.println("Nieprawidlowy wybor");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("Blad RPC: " + e.getStatus());
        }
    }
    
    public void controlOxygenMonitor(String deviceId) {
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Blad: Monitor tlenu " + deviceId + " nie znaleziony");
            return;
        }
        
        OxygenMonitorServiceGrpc.OxygenMonitorServiceBlockingStub stub = oxygenMonitorStubs.get(serverName);
        
        System.out.println("\n--- Sterowanie monitorem tlenu: " + deviceId + " ---");
        System.out.println("Pobieranie poziomu saturacji tlenu...");
        
        try {
            Hospital.GetOxygenLevelRequest oxyReq = Hospital.GetOxygenLevelRequest.newBuilder()
                .setDeviceId(deviceId)
                .build();
            
            Hospital.GetOxygenLevelResponse oxyResp = stub.getOxygenLevel(oxyReq);
            
            if (oxyResp.hasError()) {
                System.out.println("✗ Blad: " + oxyResp.getError().getMessage());
            } else {
                Hospital.OxygenReading reading = oxyResp.getReading();
                System.out.println("Saturacja tlenu:");
                System.out.println("  SpO2: " + reading.getSpo2Percentage() + "%");
                System.out.println("  Puls: " + reading.getPulseRate() + " BPM");
                System.out.println("  Jakosc: " + reading.getQuality());
                System.out.println("  Czas: " + reading.getTimestamp());
            }
        } catch (StatusRuntimeException e) {
            System.err.println("Blad RPC: " + e.getStatus());
        }
    }
    
    public void controlRoomManager(String deviceId) {
        String serverName = findServerForDevice(deviceId);
        if (serverName == null) {
            System.out.println("✗ Blad: Zarzadca sali " + deviceId + " nie znaleziony");
            return;
        }
        
        RoomManagerServiceGrpc.RoomManagerServiceBlockingStub stub = roomManagerStubs.get(serverName);
        
        System.out.println("\n--- Sterowanie zarzadca sali: " + deviceId + " ---");
        System.out.println("1. Ustaw swiatlo");
        System.out.println("2. Ustaw temperature");
        System.out.println("3. Pobierz srodowisko sali");
        System.out.print("Wybierz akcje: ");
        
        int choice = scanner.nextInt();
        scanner.nextLine();
        
        try {
            switch (choice) {
                case 1:
                    System.out.print("Wlaczyc swiatlo? (true/false): ");
                    boolean on = scanner.nextBoolean();
                    System.out.print("Jasnosc (0-100): ");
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
                        System.out.println("✗ Blad: " + lightResp.getError().getMessage());
                    }
                    break;
                    
                case 2:
                    System.out.print("Temperatura docelowa (18-28°C): ");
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
                        System.out.println("✗ Blad: " + tempResp.getError().getMessage());
                    }
                    break;
                    
                case 3:
                    Hospital.GetRoomEnvironmentRequest envReq = Hospital.GetRoomEnvironmentRequest.newBuilder()
                        .setDeviceId(deviceId)
                        .build();
                    
                    Hospital.GetRoomEnvironmentResponse envResp = stub.getRoomEnvironment(envReq);
                    
                    if (envResp.hasError()) {
                        System.out.println("✗ Blad: " + envResp.getError().getMessage());
                    } else {
                        Hospital.RoomEnvironment env = envResp.getEnvironment();
                        System.out.println("Srodowisko sali:");
                        System.out.println("  Temperatura: " + env.getTemperatureCelsius() + "°C");
                        System.out.println("  Swiatlo: " + (env.getLightsOn() ? "WLACZONE" : "WYLACZONE"));
                        System.out.println("  Poziom swiatla: " + env.getLightLevel() + "%");
                    }
                    break;
                    
                default:
                    System.out.println("Nieprawidlowy wybor");
            }
        } catch (StatusRuntimeException e) {
            System.err.println("Blad RPC: " + e.getStatus());
        }
    }
    
    public void run() {
        System.out.println("\n" + "=".repeat(80));
        System.out.println("SYSTEM STEROWANIA INTELIGENTNYM SZPITALEM");
        System.out.println("=".repeat(80));
        
        while (true) {
            System.out.println("\nMenu glowne:");
            System.out.println("1. Wylistuj wszystkie urzadzenia");
            System.out.println("2. Steruj urzadzeniem");
            System.out.println("0. Wyjscie");
            System.out.print("Wybierz opcje: ");
            
            int choice = scanner.nextInt();
            scanner.nextLine();
            
            switch (choice) {
                case 1:
                    listAllDevices();
                    break;
                    
                case 2:
                    System.out.print("Podaj ID urzadzenia: ");
                    String deviceId = scanner.nextLine();
                    
                    System.out.println("\nTyp urzadzenia:");
                    System.out.println("1. Lozko OIOM");
                    System.out.println("2. Lozko ortopedyczne");
                    System.out.println("3. Monitor serca");
                    System.out.println("4. Monitor tlenu");
                    System.out.println("5. Zarzadca sali");
                    System.out.print("Wybierz typ urzadzenia: ");
                    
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
                            System.out.println("Nieprawidlowy typ urzadzenia");
                    }
                    break;
                    
                case 0:
                    System.out.println("Zamykanie...");
                    return;
                    
                default:
                    System.out.println("Nieprawidlowa opcja");
            }
        }
    }
    
    public static void main(String[] args) {
        HospitalClient client = new HospitalClient();
        
        String groundFloorHost = "localhost";
        int groundFloorPort = 50051;
        String firstFloorHost = "localhost";
        int firstFloorPort = 50052;
        
        String envGroundHost = System.getenv("GROUND_FLOOR_HOST");
        String envGroundPort = System.getenv("GROUND_FLOOR_PORT");
        String envFirstHost = System.getenv("FIRST_FLOOR_HOST");
        String envFirstPort = System.getenv("FIRST_FLOOR_PORT");
        
        if (envGroundHost != null) groundFloorHost = envGroundHost;
        if (envGroundPort != null) groundFloorPort = Integer.parseInt(envGroundPort);
        if (envFirstHost != null) firstFloorHost = envFirstHost;
        if (envFirstPort != null) firstFloorPort = Integer.parseInt(envFirstPort);
        
        client.connectToServer("Parter", groundFloorHost, groundFloorPort);
        client.connectToServer("Pierwsze Pietro", firstFloorHost, firstFloorPort);
        
        try {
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