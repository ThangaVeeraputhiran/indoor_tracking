# ESP8266 WiFi-Based Indoor Position Tracking Setup

## Overview

This version uses **WiFi RSSI** instead of BLE for positioning with ESP8266 boards.

**Architecture:**
- **3 ESP8266 Beacons** → WiFi Access Points (fixed positions)
- **1 ESP8266 Scanner** → WiFi scanner (mobile, measures RSSI)
- **Python Server** → Same trilateration algorithm
- **Streamlit Dashboard** → Same visualization

---

## Hardware Setup

### What You Have
- **4x ESP8266** (NodeMCU, Wemos D1 Mini, or similar)
- **4x USB Micro cables**
- **4x USB power adapters** (or 3 adapters + 1 battery for scanner)
- **WiFi Router** (your home/office WiFi)
- **Laptop** (Python server)

### Physical Layout
```
Room corners:
┌─────────────────────────────────────────┐
│                                         │
│  Beacon 1 (USB powered)                 │
│  SSID: BEACON_1                         │
│  Channel 1                              │
│                                         │
│                   ★ Scanner (mobile)    │
│                   SCANNER_1             │
│                   Scans WiFi RSSI       │
│                                         │
│  Beacon 2 (USB)     Beacon 3 (USB)      │
│  SSID: BEACON_2     SSID: BEACON_3      │
│  Channel 6          Channel 11          │
│                                         │
└─────────────────────────────────────────┘
```

---

## Arduino IDE Setup

### Step 1: Install Arduino IDE
Download from: https://www.arduino.cc/en/software

### Step 2: Add ESP8266 Board Support
1. **File → Preferences**
2. Add to "Additional Boards Manager URLs":
   ```
   http://arduino.esp8266.com/stable/package_esp8266com_index.json
   ```
3. **Tools → Board → Boards Manager**
4. Search "ESP8266"
5. Install **"ESP8266 by ESP8266 Community"**

### Step 3: Install Required Libraries
**Sketch → Include Library → Manage Libraries**
- Install: `PubSubClient` (for MQTT)
- Install: `ArduinoJson` (for JSON)

---

## Flashing the Sketches

### Beacon #1 (ESP8266 as WiFi AP)

1. **Open:** `/hardware/esp8266_beacon/esp8266_beacon.ino`
2. **Set BEACON_ID:**
   ```cpp
   #define BEACON_ID 1
   ```
3. **Connect ESP8266 via USB**
4. **Tools → Board → Select your ESP8266 board**
   - NodeMCU 1.0
   - Wemos D1 R1
   - Generic ESP8266
5. **Tools → Port → Select COM port**
6. **Upload** ⬆️

### Beacon #2

1. **Change line 12:**
   ```cpp
   #define BEACON_ID 2
   ```
2. **Connect different ESP8266**
3. **Upload** ⬆️

### Beacon #3

1. **Change line 12:**
   ```cpp
   #define BEACON_ID 3
   ```
2. **Connect different ESP8266**
3. **Upload** ⬆️

### Scanner (ESP8266 WiFi Scanner)

1. **Open:** `/hardware/esp8266_scanner/esp8266_scanner.ino`
2. **Already configured with your WiFi:**
   ```cpp
   const char* ssid = "Tracker";
   const char* password = "abcdefgh";
   const char* mqtt_server = "10.192.45.65";
   ```
3. **Upload** ⬆️

---

## Configuration Files

### Update Server Configuration

**Use ESP8266 beacon config:**
```bash
# Rename or copy the ESP8266 config
copy config\beacons_esp8266.json config\beacons.json
```

**Content (SSID-based identifiers):**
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
      "position": {"x": 10.0, "y": 0.0, "z": 2.5}
    },
    {
      "address": "BEACON_3",
      "name": "Beacon_3",
      "position": {"x": 10.0, "y": 10.0, "z": 2.5}
    }
  ]
}
```

---

## Running the System

### Step 1: Power On Beacons
1. Connect Beacon 1, 2, 3 to USB power
2. Open Serial Monitor (115200 baud) to verify:
   ```
   === ESP8266 WiFi Beacon ===
   Beacon ID: 1
   SSID: BEACON_1
   Channel: 1
   Beacon is now broadcasting!
   ```

### Step 2: Verify Beacons with Phone
1. Open WiFi settings on your phone
2. You should see:
   - BEACON_1
   - BEACON_2
   - BEACON_3

### Step 3: Start Python Server
```powershell
cd "c:\Users\acer\OneDrive\Documents\Indoor position Tracking"
py server/main.py
```

### Step 4: Power On Scanner
1. Connect scanner ESP8266 to USB or battery
2. Should connect to "Tracker" WiFi
3. Should start scanning and publishing

### Step 5: Start Dashboard
```powershell
py -m streamlit run dashboard/app.py
```

Open: http://localhost:8501

---

## Verification

### Check Beacon Broadcasting
**Open Serial Monitor for each beacon:**
```
Beacon 1 active | Connected clients: 0
```

### Check Scanner
**Open Serial Monitor for scanner:**
```
--- Starting WiFi Scan ---
Scan complete. Found 15 networks
Beacon: BEACON_1 RSSI: -45 dBm (avg: -47 dBm)
Beacon: BEACON_2 RSSI: -62 dBm (avg: -63 dBm)
Beacon: BEACON_3 RSSI: -58 dBm (avg: -59 dBm)
Publishing: {"scanner_id":"SCANNER_1", ...}
Published successfully!
```

### Check Server Logs
```
Received data from SCANNER_1: 3 beacons
Position estimated: x=5.23m, y=4.87m, z=2.50m
[SCANNER_1] Position: x=5.23m, y=4.87m, z=2.50m
```

---

## Key Differences from ESP32 (BLE) Version

| Aspect | ESP32 (BLE) | ESP8266 (WiFi) |
|--------|-------------|----------------|
| **Beacon Type** | BLE advertisement | WiFi Access Point |
| **Scanner Method** | BLE scan | WiFi scan |
| **Scan Speed** | Fast (1-2s) | Slower (3-5s) |
| **Accuracy** | Better | Lower (WiFi noisier) |
| **Range** | 10-50m | 50-100m |
| **Power** | Low | Higher |
| **Code** | BLE libraries | WiFi libraries |
| **Identifier** | BLE MAC address | WiFi SSID |

---

## Troubleshooting

### Beacons Not Visible
- Check power connections
- Verify BEACON_ID is set correctly (1, 2, 3)
- Check WiFi channel conflicts
- Use phone to search for BEACON_X networks

### Scanner Not Finding Beacons
- Verify scanner connected to "Tracker" WiFi
- Check beacons are powered on
- Ensure beacons are broadcasting (Serial Monitor)
- Move scanner closer to beacons

### Server Not Receiving Data
- Check MQTT broker running: `netstat -an | find "1883"`
- Verify scanner connected to WiFi
- Check mqtt_server IP matches laptop IP
- Ensure scanner published successfully (Serial Monitor)

### Position Inaccurate
- WiFi RSSI is noisier than BLE
- Calibrate RSSI reference values in settings.json
- Increase FILTER_WINDOW_SIZE in scanner code
- Measure beacon positions accurately

---

## Power Options

### Beacons (Fixed)
**Option A:** USB adapters (recommended)
- Always on, reliable
- Cost: $3-10 each

**Option B:** Power banks
- Wireless placement
- Need recharging every 1-2 weeks
- Cost: $15-30 each

### Scanner (Mobile)
**Option A:** USB cable (testing)
- For initial setup only
- Limited mobility

**Option B:** Power bank (portable)
- 10,000 mAh lasts 8-12 hours
- Cost: $15-25
- Recommended for deployment

---

## RSSI Calibration (WiFi-Specific)

WiFi RSSI behaves differently than BLE. Update `config/settings.json`:

```json
{
  "rssi_reference": -40,
  "path_loss_exponent": 3.0
}
```

**Recommended values for WiFi:**
- rssi_reference: -35 to -45 dBm (measured at 1 meter)
- path_loss_exponent: 2.5 to 3.5 (higher for indoor WiFi)

---

## Next Steps

1. ✅ Flash all 4 ESP8266s
2. ✅ Verify beacons broadcasting
3. ✅ Test scanner detecting beacons
4. ✅ Update beacons.json with measured positions
5. ✅ Calibrate RSSI values
6. ✅ Deploy and track!

---

## Multi-Scanner Support

Same as ESP32 version—just change SCANNER_ID:

```cpp
#define SCANNER_ID "SCANNER_2"
```

Server automatically handles multiple scanners.

---

## Summary

✅ **3 Beacons:** ESP8266 as WiFi APs (BEACON_1, BEACON_2, BEACON_3)  
✅ **1 Scanner:** ESP8266 scanning WiFi RSSI  
✅ **Server:** Same Python code  
✅ **Dashboard:** Same Streamlit visualization  
✅ **Cost:** Same or cheaper than ESP32  
⚠️ **Accuracy:** Lower than BLE but still functional  

**Your ESP8266s will work perfectly for indoor position tracking!** 🚀
