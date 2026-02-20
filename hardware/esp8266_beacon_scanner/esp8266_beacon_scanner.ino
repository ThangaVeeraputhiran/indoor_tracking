/*
 * ESP8266 Beacon + Phone Scanner (Hybrid Mode)
 * 
 * This sketch:
 * 1. Creates WiFi Access Point (beacon for positioning reference)
 * 2. Scans for phone's WiFi signal and measures RSSI
 * 3. Sends phone RSSI data to server via MQTT
 * 
 * Hardware: ESP8266 (NodeMCU, Wemos D1, etc.)
 * Purpose: Stationary beacon that detects phone position
 */

#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ============ CONFIGURATION ============

// Unique beacon identifier - CHANGE THIS FOR EACH BEACON
// Beacon 1: BEACON_ID = 1, Beacon 2: BEACON_ID = 2, Beacon 3: BEACON_ID = 3
#define BEACON_ID 1

// === Beacon Settings (Creates WiFi AP for reference) ===
String apSSID = "BEACON_" + String(BEACON_ID);
const char* apPassword = "";  // Open network
const int wifiChannel = 6;

// === Home WiFi Settings (Connects to send data to server) ===
const char* stationSSID = "Tracker";  // Your home WiFi name
const char* stationPassword = "abcdefgh";  // Your home WiFi password (empty = open network)

// === MQTT Server (Python server on laptop) ===
const char* mqtt_server = "10.251.60.65";  // Change to your laptop's IP
const int mqtt_port = 1883;
const char* mqtt_topic = "indoor/position/tracking";

// === Device Detection Settings ===
// Enter the device WiFi name you want to track
const char* deviceSSID = "DEVICE_1";  // The device's WiFi SSID to track
// OR scan for any device with specific MAC (leave deviceSSID = "" to use MAC only)
const char* deviceMACAddress = "";  // Example: "AA:BB:CC:DD:EE:FF" (optional)

const int SCAN_INTERVAL = 2;  // Scan every 2 seconds
const int MIN_RSSI = -95;  // Ignore very weak signals

// ============ OBJECTS ============
WiFiClient espClient;
PubSubClient client(espClient);
unsigned long lastScanTime = 0;
unsigned long lastStatusTime = 0;

// ============ SETUP ============

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP8266 Beacon + Phone Scanner ===");
  Serial.print("Beacon ID: ");
  Serial.println(BEACON_ID);
  Serial.print("Beacon SSID: ");
  Serial.println(apSSID);
  Serial.print("Looking for device: ");
  Serial.println(deviceSSID);
  
  // === DUAL MODE: Access Point + Station ===
  WiFi.mode(WIFI_AP_STA);  // Both AP and Station mode
  delay(200);
  
  // 1. Start Access Point (Beacon)
  Serial.println("\nStarting Access Point (Beacon)...");
  bool apStarted = WiFi.softAP(apSSID.c_str(), apPassword, wifiChannel, false, 4);
  
  if (apStarted) {
    Serial.println("✓ Beacon AP started!");
    Serial.print("  AP IP: ");
    Serial.println(WiFi.softAPIP());
    Serial.print("  AP MAC: ");
    Serial.println(WiFi.softAPmacAddress());
  } else {
    Serial.println("✗ Failed to start beacon AP!");
  }
  
  // Set maximum WiFi power
  WiFi.setOutputPower(20.5);
  
  // 2. Connect to Home WiFi (to send data to server)
  Serial.println("\nConnecting to home WiFi...");
  WiFi.begin(stationSSID, stationPassword);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✓ WiFi connected!");
    Serial.print("  Station IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n✗ WiFi connection failed!");
    Serial.println("  Will continue as beacon only (no data upload)");
  }
  
  // 3. Connect to MQTT Server
  Serial.println("\nConnecting to MQTT server...");
  client.setServer(mqtt_server, mqtt_port);
  
  Serial.println("\n========================================");
  Serial.println("Setup Complete!");
  Serial.println("Beacon SSID: " + apSSID);
  Serial.println("Scanning for device: " + String(deviceSSID));
  Serial.println("========================================\n");
}

// ============ MAIN LOOP ============

void loop() {
  // Ensure MQTT connection
  if (WiFi.status() == WL_CONNECTED) {
    if (!client.connected()) {
      connectMQTT();
    }
    client.loop();
  }
  
  // Scan for device at regular intervals
  if (millis() - lastScanTime >= (SCAN_INTERVAL * 1000)) {
    scanForDevice();
    lastScanTime = millis();
  }
  
  // Print status every 30 seconds
  if (millis() - lastStatusTime >= 30000) {
    printStatus();
    lastStatusTime = millis();
  }
  
  delay(100);
}

// ============ MQTT CONNECTION ============

void connectMQTT() {
  String clientID = "BEACON_" + String(BEACON_ID);
  
  if (client.connect(clientID.c_str())) {
    Serial.println("✓ MQTT Connected");
  } else {
    Serial.print("✗ MQTT Failed, rc=");
    Serial.println(client.state());
  }
}

// ============ SCAN FOR PHONE ============

void scanForDevice() {
  Serial.println("Scanning for tracked device...");
  
  // Start WiFi scan
  int networkCount = WiFi.scanNetworks();
  
  if (networkCount == 0) {
    Serial.println("  No networks found");
    return;
  }
  
  Serial.print("  Found ");
  Serial.print(networkCount);
  Serial.println(" networks");
  Serial.print("  Looking for SSID: [");
  Serial.print(deviceSSID);
  Serial.println("]");
  
  bool deviceFound = false;
  int deviceRSSI = 0;
  String deviceMAC = "";
  String detectedSSID = "";
  
  // Look for device in scan results
  for (int i = 0; i < networkCount; i++) {
    String ssid = WiFi.SSID(i);
    String bssid = WiFi.BSSIDstr(i);
    int rssi = WiFi.RSSI(i);
    
    // DEBUG: Print all detected networks
    Serial.print("    [");
    Serial.print(i);
    Serial.print("] SSID: [");
    Serial.print(ssid);
    Serial.print("] MAC: ");
    Serial.print(bssid);
    Serial.print(" RSSI: ");
    Serial.println(rssi);
    
    // Check if this is the device we're looking for
    bool isDevice = false;
    
    // Method 1: Match by SSID (device's WiFi name)
    if (deviceSSID != nullptr && strlen(deviceSSID) > 0) {
      if (ssid == deviceSSID) {
        isDevice = true;
      }
    }
    
    // Method 2: Match by MAC address (more reliable)
    if (deviceMACAddress != nullptr && strlen(deviceMACAddress) > 0) {
      if (bssid == deviceMACAddress) {
        isDevice = true;
      }
    }
    
    if (isDevice && rssi > MIN_RSSI) {
      deviceFound = true;
      deviceRSSI = rssi;
      deviceMAC = bssid;
      detectedSSID = ssid;
      
      Serial.println("  📍 DEVICE DETECTED!");
      Serial.print("    SSID: ");
      Serial.println(ssid);
      Serial.print("    MAC: ");
      Serial.println(bssid);
      Serial.print("    RSSI: ");
      Serial.print(rssi);
      Serial.println(" dBm");
      break;
    }
  }
  
  // If device found, send data to server
  if (deviceFound) {
    sendDeviceRSSI(deviceRSSI, deviceMAC, detectedSSID);
  } else {
    Serial.println("  Device not detected");
  }
  
  // Clean up scan results
  WiFi.scanDelete();
}

// ============ SEND RSSI TO SERVER ============

void sendDeviceRSSI(int rssi, String mac, String ssid) {
  if (!client.connected()) {
    Serial.println("  ⚠ MQTT not connected, cannot send data");
    return;
  }
  
  // Create JSON message
  StaticJsonDocument<256> doc;
  
  doc["beacon_id"] = "BEACON_" + String(BEACON_ID);
  doc["device_id"] = ssid;        // Use device SSID as identifier
  doc["device_mac"] = mac;        // Also include MAC for backup
  doc["rssi"] = rssi;
  doc["timestamp"] = millis();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  // Publish to MQTT
  bool published = client.publish(mqtt_topic, jsonString.c_str());
  
  if (published) {
    Serial.print("  ✓ Sent to server: ");
    Serial.println(jsonString);
  } else {
    Serial.println("  ✗ Failed to publish");
  }
}

// ============ STATUS PRINTOUT ============

void printStatus() {
  Serial.println("\n=== STATUS UPDATE ===");
  Serial.print("Beacon ID: ");
  Serial.println(BEACON_ID);
  
  // AP Status
  Serial.print("Beacon AP: ");
  Serial.print(apSSID);
  Serial.print(" (");
  Serial.print(WiFi.softAPgetStationNum());
  Serial.println(" clients connected)");
  
  // Station Status
  Serial.print("WiFi: ");
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Connected (");
    Serial.print(WiFi.localIP());
    Serial.println(")");
  } else {
    Serial.println("Disconnected");
  }
  
  // MQTT Status
  Serial.print("MQTT: ");
  Serial.println(client.connected() ? "Connected" : "Disconnected");
  
  Serial.print("Looking for: ");
  Serial.println(deviceSSID);
  Serial.println("====================\n");
}
