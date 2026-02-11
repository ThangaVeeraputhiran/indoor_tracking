/*
 * ESP32 Indoor Position Tracker
 * 
 * This sketch scans for BLE beacons, measures RSSI values,
 * applies filtering, and sends data to Python server via WiFi
 * 
 * Hardware: ESP32 DevKit
 * IDE: Arduino IDE with ESP32 board support
 */

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <WiFi.h>
#include <PubSubClient.h>  // For MQTT
#include <ArduinoJson.h>

// ===== WiFi Configuration =====
const char* ssid = "Tracker";
const char* password = "abcdefgh";

// ===== MQTT Configuration =====
const char* mqtt_server = "10.192.45.65";  // Your Python server IP
const int mqtt_port = 1883;
const char* mqtt_topic = "indoor/position";
const char* mqtt_client_id = "ESP32_Tracker_01";

// ===== BLE Configuration =====
const int SCAN_TIME = 5;  // Scan duration in seconds
const int SCAN_INTERVAL = 2;  // Scan every 2 seconds
const int MIN_RSSI = -100;  // Ignore signals weaker than -100dBm

// ===== RSSI Filtering =====
const int FILTER_WINDOW_SIZE = 5;
const int MAX_BEACONS = 10;

// Data structures
struct BeaconData {
  String address;
  int rssi[FILTER_WINDOW_SIZE];
  int rssi_index;
  int rssi_count;
  unsigned long last_seen;
};

BeaconData beacons[MAX_BEACONS];
int beacon_count = 0;

// Objects
BLEScan* pBLEScan;
WiFiClient espClient;
PubSubClient mqttClient(espClient);

// ===== Function Declarations =====
void setupWiFi();
void setupMQTT();
void reconnectMQTT();
void scanBLE();
int getFilteredRSSI(BeaconData& beacon);
void sendDataToServer();
int findBeaconIndex(String address);

// ===== BLE Scan Callback =====
class MyAdvertisedDeviceCallbacks: public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice advertisedDevice) {
    String address = advertisedDevice.getAddress().toString().c_str();
    int rssi = advertisedDevice.getRSSI();
    
    // Filter weak signals
    if (rssi < MIN_RSSI) return;
    
    // Find or create beacon entry
    int index = findBeaconIndex(address);
    
    if (index == -1) {
      // New beacon
      if (beacon_count < MAX_BEACONS) {
        index = beacon_count++;
        beacons[index].address = address;
        beacons[index].rssi_index = 0;
        beacons[index].rssi_count = 0;
      } else {
        return;  // Max beacons reached
      }
    }
    
    // Add RSSI to circular buffer
    beacons[index].rssi[beacons[index].rssi_index] = rssi;
    beacons[index].rssi_index = (beacons[index].rssi_index + 1) % FILTER_WINDOW_SIZE;
    
    if (beacons[index].rssi_count < FILTER_WINDOW_SIZE) {
      beacons[index].rssi_count++;
    }
    
    beacons[index].last_seen = millis();
    
    Serial.printf("Beacon: %s, RSSI: %d dBm\n", address.c_str(), rssi);
  }
};

void setup() {
  Serial.begin(115200);
  Serial.println("\n=== ESP32 Indoor Position Tracker ===");
  
  // Initialize BLE
  BLEDevice::init("ESP32_Tracker");
  pBLEScan = BLEDevice::getScan();
  pBLEScan->setAdvertisedDeviceCallbacks(new MyAdvertisedDeviceCallbacks());
  pBLEScan->setActiveScan(true);
  pBLEScan->setInterval(100);
  pBLEScan->setWindow(99);
  
  Serial.println("BLE Scanner initialized");
  
  // Initialize WiFi
  setupWiFi();
  
  // Initialize MQTT
  setupMQTT();
  
  Serial.println("Setup complete!");
}

void loop() {
  // Ensure MQTT connection
  if (!mqttClient.connected()) {
    reconnectMQTT();
  }
  mqttClient.loop();
  
  // Scan for BLE beacons
  scanBLE();
  
  // Send filtered data to server
  sendDataToServer();
  
  // Remove old beacons (not seen in 10 seconds)
  unsigned long now = millis();
  for (int i = 0; i < beacon_count; i++) {
    if (now - beacons[i].last_seen > 10000) {
      // Remove beacon by shifting array
      for (int j = i; j < beacon_count - 1; j++) {
        beacons[j] = beacons[j + 1];
      }
      beacon_count--;
      i--;
    }
  }
  
  delay(SCAN_INTERVAL * 1000);
}

void setupWiFi() {
  Serial.print("Connecting to WiFi");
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
    Serial.println("\nWiFi connection failed!");
  }
}

void setupMQTT() {
  mqttClient.setServer(mqtt_server, mqtt_port);
  Serial.println("MQTT client configured");
}

void reconnectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Attempting MQTT connection...");
    
    if (mqttClient.connect(mqtt_client_id)) {
      Serial.println("connected!");
    } else {
      Serial.print("failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(" retrying in 5 seconds");
      delay(5000);
    }
  }
}

void scanBLE() {
  Serial.println("\n--- Starting BLE Scan ---");
  BLEScanResults foundDevices = pBLEScan->start(SCAN_TIME, false);
  Serial.printf("Scan complete. Found %d devices\n", foundDevices.getCount());
  pBLEScan->clearResults();
}

int getFilteredRSSI(BeaconData& beacon) {
  // Calculate mean RSSI
  if (beacon.rssi_count == 0) return 0;
  
  long sum = 0;
  for (int i = 0; i < beacon.rssi_count; i++) {
    sum += beacon.rssi[i];
  }
  
  return sum / beacon.rssi_count;
}

void sendDataToServer() {
  if (beacon_count == 0) {
    Serial.println("No beacons to send");
    return;
  }
  
  // Create JSON payload
  StaticJsonDocument<1024> doc;
  doc["device_id"] = mqtt_client_id;
  doc["timestamp"] = millis();
  
  JsonArray beacons_array = doc.createNestedArray("beacons");
  
  for (int i = 0; i < beacon_count; i++) {
    JsonObject beacon = beacons_array.createNestedObject();
    beacon["address"] = beacons[i].address;
    beacon["rssi"] = getFilteredRSSI(beacons[i]);
  }
  
  // Serialize to string
  String output;
  serializeJson(doc, output);
  
  // Publish to MQTT
  if (mqttClient.publish(mqtt_topic, output.c_str())) {
    Serial.println("Data sent to server:");
    Serial.println(output);
  } else {
    Serial.println("Failed to send data");
  }
}

int findBeaconIndex(String address) {
  for (int i = 0; i < beacon_count; i++) {
    if (beacons[i].address == address) {
      return i;
    }
  }
  return -1;  // Not found
}
