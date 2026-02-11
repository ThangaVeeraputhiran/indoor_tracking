/*
 * ESP8266 WiFi Beacon (Access Point Mode)
 * 
 * This sketch makes ESP8266 act as a WiFi beacon by creating
 * a WiFi Access Point. The scanner measures RSSI from this AP.
 * 
 * Hardware: ESP8266 (NodeMCU, Wemos D1, etc.)
 * Purpose: Stationary beacon (fixed position reference point)
 */

#include <ESP8266WiFi.h>

// ============ CONFIGURATION ============

// Unique beacon identifier - CHANGE THIS FOR EACH BEACON
// Beacon 1: BEACON_ID = 1, Beacon 2: BEACON_ID = 2, Beacon 3: BEACON_ID = 3
#define BEACON_ID 1

// WiFi Access Point settings
// Each beacon creates its own WiFi network
String apSSID = "BEACON_" + String(BEACON_ID);
const char* apPassword = "";  // Open network (no password) - easier to detect

// Channel selection (1-13, different for each beacon to reduce interference)
// Beacon 1: Channel 6, Beacon 2: Channel 6, Beacon 3: Channel 6
// Using channel 6 (most compatible) for initial testing
const int wifiChannel = 6;

// ============ SETUP ============

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP8266 WiFi Beacon ===");
  Serial.print("Beacon ID: ");
  Serial.println(BEACON_ID);
  Serial.print("SSID: ");
  Serial.println(apSSID);
  Serial.print("Channel: ");
  Serial.println(wifiChannel);
  
  // Disconnect from any previous WiFi connections
  WiFi.disconnect();
  delay(100);
  
  // Set WiFi mode to Access Point only
  WiFi.mode(WIFI_AP);
  delay(100);
  
  Serial.println("Starting Access Point...");
  
  // Configure Access Point
  // apSSID: Network name
  // apPassword: Password (use "" for open network)
  // wifiChannel: WiFi channel
  // hidden: false (visible network)
  // max_connection: 4 (allow up to 4 clients)
  bool result = WiFi.softAP(apSSID.c_str(), apPassword, wifiChannel, false, 4);
  
  if (result) {
    Serial.println("✓ Access Point started successfully!");
  } else {
    Serial.println("✗ Failed to start Access Point!");
    Serial.println("Trying again with default settings...");
    // Try simpler configuration
    WiFi.softAP(apSSID.c_str());
  }
  
  // Set WiFi power to maximum for better range
  WiFi.setOutputPower(20.5);  // Maximum power: 20.5 dBm
  
  // Wait for AP to initialize
  delay(500);
  
  // Get AP IP address
  IPAddress IP = WiFi.softAPIP();
  Serial.print("AP IP address: ");
  Serial.println(IP);
  
  // Get MAC address
  Serial.print("MAC Address: ");
  Serial.println(WiFi.softAPmacAddress());
  
  // Check if AP is really running
  Serial.print("AP Running: ");
  Serial.println(WiFi.getMode() == WIFI_AP ? "YES" : "NO");
  
  Serial.println("\n========================================");
  Serial.println("Beacon is now broadcasting!");
  Serial.println("Look for WiFi network: " + apSSID);
  Serial.println("========================================");
}

// ============ MAIN LOOP ============

void loop() {
  // Beacon just needs to stay alive and broadcast
  // Print status every 30 seconds
  static unsigned long lastStatus = 0;
  
  if (millis() - lastStatus > 30000) {
    Serial.println("\n--- Status Update ---");
    Serial.print("Beacon ");
    Serial.print(BEACON_ID);
    Serial.println(" is active");
    Serial.print("WiFi Mode: ");
    Serial.println(WiFi.getMode() == WIFI_AP ? "Access Point" : "ERROR - Not AP mode!");
    Serial.print("SSID Broadcasting: ");
    Serial.println(apSSID);
    Serial.print("Connected clients: ");
    Serial.println(WiFi.softAPgetStationNum());
    Serial.print("IP Address: ");
    Serial.println(WiFi.softAPIP());
    Serial.println("--------------------");
    lastStatus = millis();
  }
  
  delay(100);
}
