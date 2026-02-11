# ESP32 Hardware Setup Guide

## Required Hardware
- **ESP32 DevKit** (ESP32-WROOM-32 or similar)
- **BLE Beacons** (3-4 devices)
  - iBeacon compatible
  - Eddystone compatible
  - Or ESP32/Arduino configured as beacons
- **USB Cable** (for programming)
- **Power Source** (USB or battery pack)

## Arduino IDE Setup

### 1. Install ESP32 Board Support
1. Open Arduino IDE
2. Go to `File` → `Preferences`
3. Add to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Go to `Tools` → `Board` → `Boards Manager`
5. Search for "ESP32"
6. Install "ESP32 by Espressif Systems"

### 2. Install Required Libraries
Go to `Sketch` → `Include Library` → `Manage Libraries`

Install these libraries:
- **PubSubClient** (by Nick O'Leary) - for MQTT
- **ArduinoJson** (by Benoit Blanchon) - for JSON parsing

### 3. Configure the Code
Open `esp32_tracker.ino` and modify:

```cpp
// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT server (your Python server IP)
const char* mqtt_server = "192.168.1.100";
```

### 4. Upload to ESP32
1. Connect ESP32 via USB
2. Select board: `Tools` → `Board` → `ESP32 Dev Module`
3. Select port: `Tools` → `Port` → (your COM port)
4. Click Upload button
5. Open Serial Monitor (9600 baud) to see output

## Pin Configuration
ESP32 uses internal BLE radio - no external connections needed!

Optional connections:
- **LED**: GPIO 2 (built-in LED for status)
- **Button**: GPIO 0 (for reset/config)

## Beacon Setup
Configure your BLE beacons with known positions and update `config/beacons.json` on the Python server.

## Troubleshooting

### WiFi won't connect
- Check SSID and password
- Ensure 2.4GHz WiFi (ESP32 doesn't support 5GHz)
- Check router settings

### BLE scan finds no devices
- Ensure beacons are powered on
- Check beacon battery
- Reduce distance between ESP32 and beacons
- Verify beacons are in advertising mode

### MQTT connection fails
- Check server IP address
- Ensure MQTT broker is running on server
- Check firewall settings
- Verify network connectivity

## Power Consumption
- **Active scanning**: ~150mA
- **WiFi transmitting**: ~200mA
- **Deep sleep**: ~10µA

For battery operation, consider implementing deep sleep between scans.

## Performance Metrics
- **Scan frequency**: 2-5 seconds
- **Beacon capacity**: Up to 10 simultaneous
- **RSSI range**: -100 to -30 dBm
- **WiFi latency**: <100ms
