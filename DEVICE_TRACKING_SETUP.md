# 📍 ESP8266 Device Tracking Setup (4x ESP8266)

## Overview

**System Architecture:**
- **3x Fixed Beacons** → Broadcast WiFi + Scan for device
- **1x Trackable Device** → Broadcasts WiFi signal to be detected
- **Python Server** → Receives RSSI, calculates position
- **Dashboard** → Real-time position visualization

```
┌─────────────────────────────────────┐
│       Your Laptop (Server)          │
│   MQTT Broker + Dashboard           │
└─────────────────────────────────────┘
           ↑       ↑       ↑
      RSSI from beacons
           │       │       │
    ┌──────┴──┬────┴┬──────┴─────┐
    │         │     │            │
[BEACON_1] [BEACON_2] [BEACON_3] [DEVICE_1]
  WiFi AP     WiFi AP    WiFi AP   WiFi AP
  
    Beacons scan for            DEVICE broadcasts
    DEVICE_1 and measure RSSI   so beacons can detect it
```

---

## Hardware Requirements

| Item | Qty | Purpose |
|------|-----|---------|
| **ESP8266 (NodeMCU)** | 4 | 3 beacons + 1 device |
| **USB Micro Cables** | 4 | Programming + Power |
| **USB Power Adapters** | 4 | Power (beacons always on) |
| **WiFi Router** | 1 | "Tracker" network (optional) |
| **Laptop** | 1 | Python server + dashboard |

---

## Step 1: Arduino IDE Setup

### Install Arduino IDE
1. Download: https://www.arduino.cc/en/software
2. Install it

### Add ESP8266 Board Support
1. **File → Preferences**
2. Add to "Additional Boards Manager URLs":
   ```
   http://arduino.esp8266.com/stable/package_esp8266com_index.json
   ```
3. **Tools → Board → Boards Manager**
4. Search "ESP8266"
5. Install **"ESP8266 by ESP8266 Community"**

### Install Libraries
**Sketch → Include Library → Manage Libraries**
- Install: `PubSubClient` (MQTT)
- Install: `ArduinoJson` (JSON)

---

## Step 2: Flash the Sketches

### **ESP8266 #1: BEACON_1**

1. Open: `/hardware/esp8266_beacon_scanner/esp8266_beacon_scanner.ino`
2. Update configuration:
   ```cpp
   #define BEACON_ID 1
   
   const char* stationSSID = "Tracker";      // Your home WiFi
   const char* stationPassword = "abcdefgh"; // Your WiFi password
   
   const char* deviceSSID = "DEVICE_1";      // Device to track
   const char* mqtt_server = "192.168.216.65"; // Your laptop IP
   ```
3. Connect ESP8266 #1 via USB
4. **Tools → Board → Select your ESP8266 board**
5. **Tools → Port → Select COM port**
6. **Upload** ⬆️
7. Wait for "Upload complete"

### **ESP8266 #2: BEACON_2**

1. Same file, same steps
2. Change only:
   ```cpp
   #define BEACON_ID 2
   ```
3. Upload to ESP8266 #2

### **ESP8266 #3: BEACON_3**

1. Same file
2. Change:
   ```cpp
   #define BEACON_ID 3
   ```
3. Upload to ESP8266 #3

### **ESP8266 #4: DEVICE_1**

1. Open: `/hardware/esp8266_device/esp8266_device.ino`
2. Configuration (already good, but can customize):
   ```cpp
   #define DEVICE_ID 1
   #define DEVICE_NAME "DEVICE_1"  // Beacons scan for this SSID
   
   bool useHomeWiFi = false;  // Set true if device needs to send status
   ```
3. Connect ESP8266 #4 via USB
4. **Upload** ⬆️

---

## Step 3: Update Configuration Files

### `/config/beacons.json`

The beacons are already configured. Just verify the positions match your room:

```json
{
  "beacons": [
    {
      "address": "BEACON_1",
      "name": "Beacon_1",
      "position": {"x": 0.0, "y": 0.0, "z": 2.5}
    },
    {
      "address": "BEACON_2",
      "name": "Beacon_2",
      "position": {"x": 0.0, "y": 6.1, "z": 2.5}
    },
    {
      "address": "BEACON_3",
      "name": "Beacon_3",
      "position": {"x": 6.1, "y": 4.57, "z": 2.5}
    }
  ]
}
```

**Update with your actual beacon positions if different!**

### `/config/settings.json`

Already configured, but verify RSSI parameters (you'll calibrate these):

```json
{
  "rssi_reference": -25,
  "path_loss_exponent": 3.5,
  ...
}
```

---

## Step 4: Get Your Laptop IP

```powershell
ipconfig
```

Look for "IPv4 Address" (usually 192.168.x.x)

Update all 4 ESP8266s with your laptop IP:
```cpp
const char* mqtt_server = "YOUR.LAPTOP.IP";  // Example: 192.168.216.65
```

---

## Step 5: Start the System

### Terminal 1: MQTT Broker
```powershell
mosquitto -v
```

Should show: `Listening on 0.0.0.0:1883`

### Terminal 2: Python Server
```powershell
cd "c:\Users\acer\OneDrive\Documents\Indoor position Tracking"
python server/main_beacon_scanner.py
```

Should show:
```
Beacon Scanner Server initialized
Connected to MQTT broker
```

### Terminal 3: Dashboard
```powershell
cd "c:\Users\acer\OneDrive\Documents\Indoor position Tracking"
streamlit run dashboard/app.py
```

Opens: `http://localhost:8501`

---

## Step 6: Power On Hardware

1. **Connect BEACON_1, BEACON_2, BEACON_3 to USB power** (always on)
2. **Connect DEVICE_1 to USB or battery** (the tracked device)
3. Wait 5-10 seconds for all to connect

### Verify Each ESP8266

Open Serial Monitor for each (115200 baud):

**Beacons should show:**
```
=== ESP8266 Beacon + Device Scanner ===
Beacon ID: 1
Beacon SSID: BEACON_1
Looking for device: DEVICE_1
✓ Beacon AP started!
✓ WiFi connected!
✓ MQTT Connected
Scanning for device...
📍 DEVICE DETECTED!
  SSID: DEVICE_1
  RSSI: -52 dBm
✓ Sent to server: {"beacon_id":"BEACON_1",...}
```

**Device should show:**
```
=== ESP8266 Trackable Device ===
Device Name: DEVICE_1
Device ID: 1
Broadcasting WiFi signal for beacons to detect...
✓ Device AP started!
Device SSID: DEVICE_1
Device IP: 192.168.4.1
========================================
Device Ready!
Beacons should detect: DEVICE_1
========================================
```

---

## Step 7: Verify Server is Receiving Data

Check server logs:
```
Beacon BEACON_1 detected device DEVICE_1: -52 dBm
Beacon BEACON_2 detected device DEVICE_1: -67 dBm
Beacon BEACON_3 detected device DEVICE_1: -71 dBm
[Device DEVICE_1] Position: x=2.03m, y=3.56m, z=2.50m
✅ Published position to MQTT
```

---

## Step 8: Calibrate RSSI (Important!)

1. Open Dashboard: `http://localhost:8501`
2. Go to **🔧 RSSI Calibration** in sidebar
3. Place DEVICE_1 **exactly 1 meter** from each beacon
4. Record 3-5 RSSI readings at 1m, 2m, 3m
5. Click **"🧮 Calculate Calibration"**
6. Click **"💾 Save Calibration"**

This is critical for accurate positioning!

---

## Step 9: Test Positioning

1. Move DEVICE_1 around the room
2. Watch position update on dashboard (2D/3D tabs)
3. Check diagnostics for:
   - ✅ All distances reasonable (not 0.08m or 8.91m)
   - ✅ Position changes as you move
   - ✅ Green checkmark if inside beacon triangle

---

## Troubleshooting

### Device not detected by beacons
- Check DEVICE_1 is powered on
- Verify `deviceSSID = "DEVICE_1"` in beacon code matches device `#define DEVICE_NAME "DEVICE_1"`
- Check beacons connected to "Tracker" WiFi
- Try using MAC address instead of SSID

### Server not receiving MQTT messages
- Check MQTT broker running: `mosquitto -v`
- Verify mqtt_server IP is correct on all ESPs
- Check firewall allows 1883 port
- Look at serial monitor output on beacons

### Position is wrong
- **First:** Recalibrate RSSI (Step 8)
- Verify beacon positions in config/beacons.json
- Check device has line-of-sight to all 3 beacons
- Ensure 3+ beacons detecting device (check server logs)

### RSSI values are extreme (0.08m or 91m)
- RSSI calibration is wrong
- Recalibrate: delete current settings, redo Step 8
- Reference RSSI should be -40 to -50 dBm
- Path loss exponent should be 2.0-3.5

---

## How Position is Calculated

1. **BEACON_1 detects DEVICE_1 → RSSI:-52 dBm**
2. **BEACON_2 detects DEVICE_1 → RSSI:-67 dBm**
3. **BEACON_3 detects DEVICE_1 → RSSI:-71 dBm**
4. Server converts RSSI → distances using calibrated model
5. Trilateration: solves 3 sphere equations → position
6. Dashboard displays: (x, y, z) coordinates

---

## Files Modified/Created

| File | Purpose | Status |
|------|---------|--------|
| `/hardware/esp8266_device/esp8266_device.ino` | NEW: Device firmware | ✅ Created |
| `/hardware/esp8266_beacon_scanner/esp8266_beacon_scanner.ino` | Updated: Scan for device instead of phone | ✅ Modified |
| `/server/main_beacon_scanner.py` | Updated: Handle device tracking | ✅ Modified |
| `/config/beacons.json` | Beacon positions (no changes) | ✅ Verified |
| `/dashboard/app.py` | Already supports device tracking | ✅ Works |

---

## Quick Start Checklist

- [ ] Flash 3x beacons with BEACON_ID 1, 2, 3
- [ ] Flash 1x device with DEVICE_1
- [ ] Update all 4 ESPs with your laptop IP (mqtt_server)
- [ ] Update all 4 ESPs with home WiFi credentials (stationSSID, stationPassword)
- [ ] Power on MQTT broker
- [ ] Power on all 4 ESP8266s
- [ ] Run Python server: `python server/main_beacon_scanner.py`
- [ ] Run dashboard: `streamlit run dashboard/app.py`
- [ ] Calibrate RSSI (measure at 1m, 2m, 3m)
- [ ] Test: Move device around, watch position update

---

## Success Criteria

✅ Position updates as device moves  
✅ Position stays inside beacon triangle  
✅ Distance to beacons reasonable (1-15m)  
✅ All 3 beacons detecting device  
✅ RSSI calibration shows reasonable parameters  
✅ Accuracy within 1-2 meters
