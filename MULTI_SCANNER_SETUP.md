# ESP32 Multi-Scanner Setup Guide

## Overview

**Current Setup (Option A - Start Here):**
- **1 Mobile Scanner** (ESP32 #1 / SCANNER_1) - scans beacons and publishes RSSI data
- **3 Stationary Beacons** (ESP32 #2, #3, #4) - broadcast BLE advertisements
- Tracks **1 person/object** in real-time

**Future Scaling (Option B - Add Anytime):**
- Add **SCANNER_2, SCANNER_3, ...** to track multiple people simultaneously
- No changes needed to beacons or server code
- All scanners use the same 3 beacons as reference points
- Dashboard automatically shows all positions

---

## Current Hardware Setup (Option A)

### What You Have For Current Setup
- **1x ESP32** for mobile scanner (SCANNER_1)
- **3x ESP32** for beacons (Beacon 1, 2, 3)
- USB cables for programming
- WiFi router
- Python server (your laptop)

### Physical Layout
```
Room corners (example):
┌─────────────────────────────┐
│ Beacon #1 (0,0,2.5)     ┌──┐│
│ 11:22:33:44:55:01       │  ││
│                          │  ││
│                          │  ││
│   Mobile Scanner         │  ││
│   SCANNER_1 (moving)     └──┘│
│                              │
│  ┌─────────────────────┐     │
│  │ Beacon #2 (10,0)    │     │
│  │ 11:22:33:44:55:02   │     │
│  └─────────────────────┘     │
│                              │
│  Beacon #3 (10,10,2.5)       │
│  11:22:33:44:55:03           │
└─────────────────────────────┘
```

---

## Arduino IDE Setup

### Step 1: Install Arduino IDE
1. Download from https://www.arduino.cc/en/software
2. Install it on your laptop
3. Open Arduino IDE

### Step 2: Add ESP32 Board Support
1. Go to **File → Preferences**
2. Find "Additional Boards Manager URLs"
3. Add this URL:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Click **OK**
5. Go to **Tools → Board → Boards Manager**
6. Search for "ESP32"
7. Install "ESP32 by Espressif Systems"
8. Click **Close**

### Step 3: Install Required Libraries
1. Go to **Sketch → Include Library → Manage Libraries**
2. Search and install:
   - **PubSubClient** by Nick O'Leary
   - **ArduinoJson** by Benoit Blanchon
3. Click **Close**

---

## Flashing the Sketches

### Programming Steps for Each ESP32

#### **ESP32 #1: Mobile Scanner (SCANNER_1)**

1. **Edit the sketch** - Open `/hardware/esp32_scanner/esp32_scanner.ino`
2. **Update WiFi credentials** (lines ~27-28):
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";           // Your WiFi network name
   const char* password = "YOUR_WIFI_PASSWORD";   // Your WiFi password
   ```

3. **Update MQTT server** (line ~31):
   ```cpp
   const char* mqtt_server = "192.168.1.100";  // Your laptop's local IP
   ```
   - **Find your laptop's IP**: Open PowerShell and run:
     ```powershell
     ipconfig
     ```
   - Look for "IPv4 Address" (usually 192.168.x.x)

4. **Update scanner ID** (line ~21):
   ```cpp
   #define SCANNER_ID "SCANNER_1"
   ```

5. **Connect ESP32 to USB** on your laptop
6. Go to **Tools → Port** and select your ESP32's COM port
7. Go to **Tools → Board** and select "ESP32"
8. Click **Upload** (⬆️ button)
9. Wait for "Upload complete" message

#### **ESP32 #2: Beacon #1 (11:22:33:44:55:01)**

1. **Open sketch** - `/hardware/esp32_beacon/esp32_beacon.ino`
2. **Update beacon ID** (line ~19):
   ```cpp
   #define BEACON_ID 1
   ```
   - This automatically sets MAC to `11:22:33:44:55:01`

3. **Upload to ESP32 #2** (same steps as above)

#### **ESP32 #3: Beacon #2 (11:22:33:44:55:02)**

1. **Open sketch** - `/hardware/esp32_beacon/esp32_beacon.ino`
2. **Update beacon ID** (line ~19):
   ```cpp
   #define BEACON_ID 2
   ```
   - This automatically sets MAC to `11:22:33:44:55:02`

3. **Upload to ESP32 #3**

#### **ESP32 #4: Beacon #3 (11:22:33:44:55:03)**

1. **Open sketch** - `/hardware/esp32_beacon/esp32_beacon.ino`
2. **Update beacon ID** (line ~19):
   ```cpp
   #define BEACON_ID 3
   ```
   - This automatically sets MAC to `11:22:33:44:55:03`

3. **Upload to ESP32 #4**

---

## Configuration Files

All configurations are already set up. Just verify:

### `/config/beacons.json`
```json
{
  "beacons": [
    {
      "address": "11:22:33:44:55:01",
      "name": "Beacon_1",
      "position": {"x": 0.0, "y": 0.0, "z": 2.5}
    },
    {
      "address": "11:22:33:44:55:02",
      "name": "Beacon_2",
      "position": {"x": 10.0, "y": 0.0, "z": 2.5}
    },
    {
      "address": "11:22:33:44:55:03",
      "name": "Beacon_3",
      "position": {"x": 10.0, "y": 10.0, "z": 2.5}
    }
  ]
}
```

**TODO:** Update beacon positions with actual measured coordinates in your room.

### `/config/settings.json`
✅ Already configured for localhost:1883

---

## Running the System

### Step 1: Start the MQTT Broker
```powershell
net start mosquitto
```
(Should already be running)

### Step 2: Start Python Server
```powershell
cd c:\Users\acer\OneDrive\Documents\Indoor position Tracking
py server/main.py
```

### Step 3: Power On All ESP32s
1. Connect ESP32 #1 (scanner) to USB or USB power adapter
2. Connect ESP32 #2, #3, #4 (beacons) to power

### Step 4: Verify Connections
- **ESP32 #1** should connect to WiFi and MQTT
- **Beacons** should start broadcasting BLE
- **Server** should log: `Received data from SCANNER_1: 3 beacons`

### Step 5: Start Dashboard
```powershell
py -m streamlit run dashboard/app.py
```

Open browser to http://localhost:8501

---

## Multi-Scanner Support (Scaling for Multiple Devices)

### Current: 1 Scanner Tracking 1 Person
✅ This is your starting configuration and works perfectly.

### Future: N Scanners Tracking N People
The system is **already ready** to add more trackers. No code changes needed!

### How to Add More Scanners (SCANNER_2, SCANNER_3, etc.)

If you want to track **multiple people simultaneously**:

#### **Get a 5th ESP32** (for SCANNER_2)
- Will have 4 beacons total (existing 3 + this new scanner)
- Or keep 3 beacons and share them

#### **Flash ESP32 as SCANNER_2:**

1. Edit `/hardware/esp32_scanner/esp32_scanner.ino`
2. Change line 21:
   ```cpp
   #define SCANNER_ID "SCANNER_2"
   ```
3. Update WiFi credentials (same as SCANNER_1)
4. Update MQTT server IP (same as SCANNER_1)
5. Upload to new ESP32

#### **Server Automatically:**
- ✅ Receives from both SCANNER_1 and SCANNER_2
- ✅ Calculates **separate positions** for each
- ✅ Stores in CSV with `scanner_id` column
- ✅ Displays both on dashboard

#### **Example: Tracking 3 People**
```
ESP32 Inventory:
├─ Beacon 1 (fixed)
├─ Beacon 2 (fixed)
├─ Beacon 3 (fixed)
├─ SCANNER_1 (Person 1, mobile) ← exists
├─ SCANNER_2 (Person 2, mobile) ← add
└─ SCANNER_3 (Person 3, mobile) ← add

Total ESP32s needed: 6
```

### No Configuration Changes Needed
- Beacons stay at same positions
- Server code unchanged
- Dashboard updated automatically
- Just flash new ESP32 with different SCANNER_ID

---

## Simulator Multi-Scanner Mode

### Test Multiple Scanners Without Hardware

Edit `/server/simulate_esp32.py`:
```python
MULTI_SCANNER_MODE = True
NUM_SCANNERS = 2  # or 3, 4, etc.
```

Then run:
```powershell
py server/simulate_esp32.py
```

This publishes data from multiple simulated scanners at different positions for testing.

---

## Summary

| Mode | Scanners | Beacons | Use Case |
|------|----------|---------|----------|
| **Current (Option A)** | 1 (SCANNER_1) | 3 | Track 1 person/object |
| **Future (Option B)** | 2+ (SCANNER_1, 2, 3...) | 3 | Track multiple people simultaneously |
| **Max Practical** | Unlimited* | 3+ | As many as you want |

*Limited by WiFi bandwidth and CPU, but easily 10+ scanners

All software is **ready right now for multi-scanner support**. Just add more ESP32s when needed!

---

## Troubleshooting

### ESP32 Won't Connect to WiFi
- Check SSID and password are correct and no special characters
- Verify WiFi network is 2.4GHz (not 5GHz)
- Check laptop IP is correct

### Server Doesn't Receive Data
- Verify Mosquitto is running: `netstat -an | find "1883"`
- Check ESP32 is on same WiFi network
- Check MQTT server IP in sketch matches laptop IP

### Position Estimates are Inaccurate
- Verify beacon positions in `beacons.json` match actual physical positions
- Measure positions in meters from corner (0,0,0)
- Ensure beacons are at same height or update Z coordinate

### Beacon Broadcast Issues
- Check beacon sketch has correct BEACON_ID (1, 2, or 3)
- Power cylce the beacon ESP32
- Verify no two beacons have same ID

---

## Data Files

Data is automatically logged to `/data/logs/`:

- `positions_YYYYMMDD_HHMMSS.csv` - Estimated positions
  - Columns: `timestamp, scanner_id, x, y, z`
- `rssi_YYYYMMDD_HHMMSS.json` - Raw RSSI measurements

---

## Next Steps

### Phase 1: Deploy Option A (Current Setup)
1. ✅ Flash all 4 ESP32s with correct sketches:
   - 1x SCANNER_1 with scanner code
   - 3x Beacons (1, 2, 3) with beacon code
2. ✅ Power on all devices
3. ✅ Verify server receives data from SCANNER_1
4. ✅ Check dashboard shows position in real-time
5. ⏳ Measure and update beacon positions for accuracy
6. ⏳ Fine-tune RSSI calibration if needed

### Phase 2: Scale to Option B (When Ready)
- Get more ESP32 devices (5th, 6th, 7th, etc.)
- Flash as SCANNER_2, SCANNER_3, etc.
- No changes to server/beacons needed
- Dashboard automatically shows all positions
- See **Multi-Scanner Support** section above for details

---

## Which Option Do You Want?

- **Option A (Recommended - Start): 1 SCANNER + 3 BEACONS** ← You're here
  - Tracks 1 person/object
  - 4 ESP32s total
  - Perfect for initial deployment

- **Option B (Add Later): 2+ SCANNERS + 3 BEACONS** 
  - Tracks multiple people
  - Requires additional ESP32s
  - No code changes when upgrading to this

---

## Support

For issues:
1. Check Arduino IDE serial monitor (Tools → Serial Monitor) for esp32 debug messages
2. Check Python server logs for MQTT connection errors
3. Verify all 4 ESP32s are powered and on correct WiFi
