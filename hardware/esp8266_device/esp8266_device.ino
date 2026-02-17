/*
 * ESP8266 Trackable Device
 * 
 * This sketch:
 * 1. Broadcasts a WiFi signal (AP mode) so beacons can detect it
 * 2. Optionally connects to home WiFi for data transmission
 * 3. Provides a unique identifier for position tracking
 * 
 * Hardware: ESP8266 (NodeMCU, Wemos D1, Lolin, etc.)
 * Purpose: Mobile device to be tracked by 3 beacons
 */

#include <ESP8266WiFi.h>
#include <ArduinoJson.h>

// ============ CONFIGURATION ============

// Unique device identifier - CHANGE THIS IF YOU HAVE MULTIPLE DEVICES
#define DEVICE_ID 1
#define DEVICE_NAME "DEVICE_1"  // Beacons will scan for this SSID

// === Device WiFi AP Settings (Beacons will detect this) ===
String apSSID = String(DEVICE_NAME);  // Beacons scan for this
const char* apPassword = "";          // Open network (no password)
const int wifiChannel = 6;

// === Home WiFi Settings (Optional - for sending device status) ===
const char* stationSSID = "Tracker";      // Your home WiFi name
const char* stationPassword = "abcdefgh"; // Your home WiFi password
bool useHomeWiFi = false;                 // Set to true if using home WiFi

// === Optional: Known beacon SSIDs for reference ===
const char* beacon1SSID = "BEACON_1";
const char* beacon2SSID = "BEACON_2";
const char* beacon3SSID = "BEACON_3";

// ============ OBJECTS ============
unsigned long lastStatusTime = 0;
int clientCount = 0;

// ============ SETUP ============

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP8266 Trackable Device ===");
  Serial.print("Device Name: ");
  Serial.println(DEVICE_NAME);
  Serial.print("Device ID: ");
  Serial.println(DEVICE_ID);
  Serial.println("Broadcasting WiFi signal for beacons to detect...\n");
  
  // Configure WiFi mode
  if (useHomeWiFi) {
    Serial.println("WiFi Mode: AP + Station (Both)");
    WiFi.mode(WIFI_AP_STA);  // Both Access Point and Station
    delay(200);
    
    // Connect to home WiFi
    Serial.print("Connecting to home WiFi: ");
    Serial.println(stationSSID);
    WiFi.begin(stationSSID, stationPassword);
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
      delay(500);
      Serial.print(".");
      attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
      Serial.println("\n✓ Home WiFi connected!");
      Serial.print("  Station IP: ");
      Serial.println(WiFi.localIP());
    } else {
      Serial.println("\n⚠ Home WiFi connection failed - continuing in AP mode only");
    }
  } else {
    Serial.println("WiFi Mode: AP Only (Device broadcasts only)");
    WiFi.mode(WIFI_AP);  // Access Point mode only
    delay(200);
  }
  
  // Start Access Point (This broadcasts the signal beacons will detect)
  Serial.println("\nStarting Access Point (Device Beacon)...");
  bool apStarted = WiFi.softAP(apSSID.c_str(), apPassword, wifiChannel, false, 4);
  
  if (apStarted) {
    Serial.println("✓ Device AP started!");
    Serial.print("  Device SSID: ");
    Serial.println(apSSID);
    Serial.print("  Device IP: ");
    Serial.println(WiFi.softAPIP());
    Serial.print("  Device MAC: ");
    Serial.println(WiFi.softAPmacAddress());
  } else {
    Serial.println("✗ Failed to start device AP!");
  }
  
  // Set maximum WiFi power
  WiFi.setOutputPower(20.5);
  
  Serial.println("\n========================================");
  Serial.println("Device Ready!");
  Serial.println("Beacons should detect: " + apSSID);
  Serial.println("========================================\n");
}

// ============ MAIN LOOP ============

void loop() {
  // Print status every 30 seconds
  if (millis() - lastStatusTime >= 30000) {
    printStatus();
    lastStatusTime = millis();
  }
  
  delay(100);
}

// ============ STATUS PRINTOUT ============

void printStatus() {
  Serial.println("\n--- Device Status ---");
  Serial.print("Device Name: ");
  Serial.println(DEVICE_NAME);
  
  Serial.print("AP IP: ");
  Serial.println(WiFi.softAPIP());
  
  Serial.print("Connected Clients: ");
  Serial.println(WiFi.softAPgetStationNum());
  
  if (useHomeWiFi && WiFi.status() == WL_CONNECTED) {
    Serial.print("Station IP: ");
    Serial.println(WiFi.localIP());
    Serial.print("Signal Quality: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  }
  
  Serial.println("--- Beacons should be scanning for: " + apSSID + " ---");
  Serial.println();
}

// ============ INFO ============
/*
HOW THIS WORKS:

1. This device broadcasts a WiFi network named "DEVICE_1" (or your chosen name)
2. Beacons (BEACON_1, BEACON_2, BEACON_3) scan WiFi networks
3. Each beacon detects this device and measures RSSI (signal strength)
4. Each beacon sends RSSI to the server via MQTT
5. Server receives RSSI from all 3 beacons
6. Server calculates this device's position using trilateration
7. Dashboard shows real-time position

DEVICE:
- Always broadcasting (doesn't need to connect anywhere)
- Can be battery-powered
- Lightweight, minimal battery drain
- Unique SSID for identification

CONFIGURATION:
- Change DEVICE_NAME to identify different devices (DEVICE_1, DEVICE_2, etc)
- Optional: Enable useHomeWiFi if you want the device to send status updates
- Make sure beacons are configured to scan for this device's SSID

BEACON CONFIGURATION (in beacon sketch):
  const char* phoneSSID = "DEVICE_1";  // Update to match this device's SSID
*/
