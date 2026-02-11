/*
 * ESP8266 WiFi Scanner (Indoor Position Tracker)
 * 
 * This sketch scans for WiFi beacon access points, measures RSSI values,
 * and sends data to Python server via WiFi/MQTT
 * 
 * Hardware: ESP8266 (NodeMCU, Wemos D1, etc.)
 * Purpose: Mobile scanner that detects beacon positions
 */

#include <ESP8266WiFi.h>
#include <PubSubClient.h>  // For MQTT
#include <ArduinoJson.h>

// ===== SCANNER IDENTIFICATION =====
// Set unique SCANNER_ID for each mobile scanner
// Scanner 1: "SCANNER_1", Scanner 2: "SCANNER_2", etc.
#define SCANNER_ID "SCANNER_1"

// ===== WiFi Configuration =====
// Connect to your home/office WiFi (NOT the beacon APs)
const char* ssid = "Tracker";
const char* password = "abcdefgh";

// ===== MQTT Configuration =====
const char* mqtt_server = "10.192.45.65";  // Your Python server IP (laptop local IP)
const int mqtt_port = 1883;
const char* mqtt_topic = "indoor/position/tracking";  // Server listens on this topic

// ===== WiFi Scanning Configuration =====
const int SCAN_INTERVAL = 3;  // Scan every 3 seconds (WiFi scans are slower than BLE)
const int MIN_RSSI = -100;  // Ignore signals weaker than -100dBm

// ===== RSSI Filtering =====
const int FILTER_WINDOW_SIZE = 3;  // Smaller window for WiFi (slower updates)
const int MAX_BEACONS = 10;

// Data structures
struct BeaconData {
  String ssid;
  int rssi[FILTER_WINDOW_SIZE];
  int rssi_index;
  int rssi_count;
  unsigned long last_seen;
};

BeaconData beacons[MAX_BEACONS];
int beacon_count = 0;

// Objects
WiFiClient espClient;
PubSubClient client(espClient);
unsigned long lastScanTime = 0;

// ============ SETUP ============

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP8266 Indoor Position Tracker ===");
  Serial.print("Scanner ID: ");
  Serial.println(SCANNER_ID);
  Serial.print("WiFi SSID: ");
  Serial.println(ssid);
  Serial.print("MQTT Server: ");
  Serial.print(mqtt_server);
  Serial.print(":");
  Serial.println(mqtt_port);
  
  // Initialize WiFi in Station mode
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  delay(100);
  
  // Connect to WiFi
  initWiFi();
  
  // Initialize MQTT
  client.setServer(mqtt_server, mqtt_port);
  
  Serial.println("Initialization complete. Starting WiFi scan...");
}

// ============ MAIN LOOP ============

void loop() {
  // Ensure MQTT connection
  if (!client.connected()) {
    connectMQTT();
  }
  client.loop();
  
  // Perform WiFi scan at intervals
  if (millis() - lastScanTime >= (SCAN_INTERVAL * 1000)) {
    performWiFiScan();
    lastScanTime = millis();
  }
  
  delay(100);
}

// ============ WiFi CONNECTION ============

void initWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nFailed to connect to WiFi");
  }
}

// ============ MQTT CONNECTION ============

void connectMQTT() {
  Serial.print("Connecting to MQTT...");
  
  if (client.connect(SCANNER_ID)) {
    Serial.println("Connected!");
    Serial.print("Publishing to topic: ");
    Serial.println(mqtt_topic);
  } else {
    Serial.print("Failed, rc=");
    Serial.println(client.state());
    delay(5000);
  }
}

// ============ WiFi SCANNING ============

void performWiFiScan() {
  Serial.println("\n--- Starting WiFi Scan ---");
  
  // Reset beacon array
  beacon_count = 0;
  
  // Scan for WiFi networks
  int n = WiFi.scanNetworks();
  
  Serial.print("Scan complete. Found ");
  Serial.print(n);
  Serial.println(" networks");
  
  // Process scan results
  for (int i = 0; i < n; i++) {
    String networkSSID = WiFi.SSID(i);
    int rssi = WiFi.RSSI(i);
    
    // Only process beacon networks (BEACON_1, BEACON_2, BEACON_3)
    if (!networkSSID.startsWith("BEACON_")) {
      continue;
    }
    
    // Filter by signal strength
    if (rssi < MIN_RSSI) {
      continue;
    }
    
    // Check if this beacon is already tracked
    int beaconIndex = -1;
    for (int j = 0; j < beacon_count; j++) {
      if (beacons[j].ssid == networkSSID) {
        beaconIndex = j;
        break;
      }
    }
    
    // Add new beacon if not found
    if (beaconIndex == -1 && beacon_count < MAX_BEACONS) {
      beaconIndex = beacon_count;
      beacons[beaconIndex].ssid = networkSSID;
      beacons[beaconIndex].rssi_index = 0;
      beacons[beaconIndex].rssi_count = 0;
      beacon_count++;
    }
    
    // Add RSSI to circular buffer
    if (beaconIndex >= 0) {
      beacons[beaconIndex].rssi[beacons[beaconIndex].rssi_index] = rssi;
      beacons[beaconIndex].rssi_index = (beacons[beaconIndex].rssi_index + 1) % FILTER_WINDOW_SIZE;
      if (beacons[beaconIndex].rssi_count < FILTER_WINDOW_SIZE) {
        beacons[beaconIndex].rssi_count++;
      }
      beacons[beaconIndex].last_seen = millis();
      
      Serial.print("Beacon: ");
      Serial.print(networkSSID);
      Serial.print(" RSSI: ");
      Serial.print(rssi);
      Serial.print(" dBm (avg: ");
      Serial.print(getAverageRSSI(beaconIndex));
      Serial.println(" dBm)");
    }
  }
  
  // Publish to MQTT
  if (beacon_count > 0) {
    publishToMQTT();
  } else {
    Serial.println("No beacons detected in this scan.");
  }
  
  // Free memory used by scan
  WiFi.scanDelete();
}

// ============ RSSI FILTERING ============

int getAverageRSSI(int beaconIndex) {
  if (beacons[beaconIndex].rssi_count == 0) return 0;
  
  int sum = 0;
  for (int i = 0; i < beacons[beaconIndex].rssi_count; i++) {
    sum += beacons[beaconIndex].rssi[i];
  }
  return sum / beacons[beaconIndex].rssi_count;
}

// ============ MQTT PUBLISHING ============

void publishToMQTT() {
  // Create JSON payload
  StaticJsonDocument<1024> doc;
  
  // Add scanner identification
  doc["scanner_id"] = SCANNER_ID;
  doc["device_id"] = String(SCANNER_ID);
  doc["timestamp"] = millis();
  
  // Add beacon data
  JsonArray beaconsArray = doc.createNestedArray("beacons");
  
  for (int i = 0; i < beacon_count; i++) {
    JsonObject beaconObj = beaconsArray.createNestedObject();
    beaconObj["address"] = beacons[i].ssid;  // Use SSID as identifier
    beaconObj["rssi"] = getAverageRSSI(i);
  }
  
  // Serialize and publish
  String jsonString;
  serializeJson(doc, jsonString);
  
  Serial.print("Publishing: ");
  Serial.println(jsonString);
  
  if (client.publish(mqtt_topic, jsonString.c_str())) {
    Serial.println("Published successfully!");
  } else {
    Serial.println("Publish failed!");
  }
}
