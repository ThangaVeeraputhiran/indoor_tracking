/*
 * ESP32 BLE Beacon Advertiser
 * Broadcasts BLE advertisement continuously for position tracking
 * 
 * Hardware: ESP32 Development Board
 * Purpose: Stationary beacon (fixed position reference point)
 * 
 * This sketch makes the ESP32 act as a BLE beacon by advertising
 * a continuous BLE packet. Mobile scanners detect this beacon and
 * measure RSSI for trilateration.
 */

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEBeacon.h>

// ============ CONFIGURATION ============

// Unique beacon identifier - set this differently for each beacon
// Example: BEACON_ID = 1, 2, 3 for three different beacons
#define BEACON_ID 1

// Fixed MAC address for this beacon
// Format: AA:BB:CC:DD:EE:FF (each beacon gets unique last bytes)
// Beacon 1: 11:22:33:44:55:01
// Beacon 2: 11:22:33:44:55:02
// Beacon 3: 11:22:33:44:55:03
uint8_t beaconMAC[6] = {0x11, 0x22, 0x33, 0x44, 0x55, BEACON_ID};

// BLE UUID for the beacon (can be any UUID)
#define BEACON_UUID "12345678-1234-5678-1234-567812345678"

// TX Power for RSSI calibration (-59 dBm for 1 meter)
#define TX_POWER -59

// Beacon broadcast interval (milliseconds)
#define BROADCAST_INTERVAL 500  // Broadcast every 500ms

// ============ GLOBAL VARIABLES ============

BLEAdvertising *pAdvertising;
unsigned long lastBroadcast = 0;

// ============ SETUP ============

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP32 BLE Beacon Advertiser ===");
  Serial.print("Beacon ID: ");
  Serial.println(BEACON_ID);
  Serial.print("Fixed MAC: ");
  printMAC(beaconMAC);
  
  // Initialize BLE
  initBLE();
  
  Serial.println("Beacon initialized. Broadcasting continuously...");
}

// ============ MAIN LOOP ============

void loop() {
  // Beacon broadcasts automatically, monitor serial
  delay(1000);
  
  // Print status every 5 seconds
  static unsigned long lastStatus = 0;
  if (millis() - lastStatus > 5000) {
    Serial.print("Beacon ");
    Serial.print(BEACON_ID);
    Serial.println(" broadcasting...");
    lastStatus = millis();
  }
}

// ============ BLE INITIALIZATION ============

void initBLE() {
  // Initialize BLE
  BLEDevice::init("ESP32_BEACON_" + String(BEACON_ID));
  
  // Set fixed MAC address
  esp_base_mac_addr_set(beaconMAC);
  
  // Create advertising object
  pAdvertising = BLEDevice::getAdvertising();
  
  // Create BLE beacon object
  BLEBeacon oBeacon = BLEBeacon();
  oBeacon.setUUID(BLEUUID(BEACON_UUID));
  oBeacon.setMajor(1000 + BEACON_ID);  // Unique major for each beacon
  oBeacon.setMinor(0);
  oBeacon.setSignalPower(TX_POWER);
  oBeacon.setManufacturerData(oBeacon.getData());
  
  // Set advertising data
  BLEAdvertisementData oAdvertisementData = BLEAdvertisementData();
  oAdvertisementData.setFlags(0x06);  // LE General Discoverable Mode, BR/EDR Not Supported
  oAdvertisementData.setCompleteServices(BLEUUID(oBeacon.getUUID()));
  oAdvertisementData.setManufacturerData(oBeacon.getData());
  pAdvertising->setAdvertisementData(oAdvertisementData);
  
  // Set scan response data
  BLEAdvertisementData oScanResponseData = BLEAdvertisementData();
  oScanResponseData.setCompleteLocalName("BEACON_" + String(BEACON_ID));
  pAdvertising->setScanResponseData(oScanResponseData);
  
  // Configure advertising parameters
  pAdvertising->setMinPreferred(0x06);
  pAdvertising->setMaxPreferred(0x12);
  
  // Start broadcasting
  pAdvertising->start();
}

// ============ UTILITY FUNCTIONS ============

void printMAC(uint8_t *mac) {
  for (int i = 0; i < 6; i++) {
    if (mac[i] < 0x10) Serial.print("0");
    Serial.print(mac[i], HEX);
    if (i < 5) Serial.print(":");
  }
  Serial.println();
}
