# 📱 Indoor Position Tracking - CORRECT SETUP

## ✅ **The Right Way (Beacon Scanner Mode)**

Your **3 ESP8266 beacons scan for your phone** and send data to the server!

---

## 🎯 System Architecture

```
┌──────────────────────────────────────────────────────────┐
│                   Your Laptop (Server)                   │
│  MQTT Broker + Position Calculator + Dashboard           │
└──────────────────────────────────────────────────────────┘
           ↑           ↑           ↑
           │ sends     │ sends     │ sends
    [BEACON_1]    [BEACON_2]    [BEACON_3]
    on WiFi#1    on WiFi#2     on WiFi#3
    
           ↓           ↓           ↓
    Scans for:    Scans for:    Scans for:
    [Your Phone]  [Your Phone]  [Your Phone]
    WiFi Hotspot  WiFi Hotspot  WiFi Hotspot
```

---

## 📋 **What Each Device Does:**

### **ESP8266 Beacon #1**
- ✅ Creates WiFi network: **BEACON_1** (visible reference point)
- ✅ Connects to home WiFi: **Tracker**
- ✅ Scans for your phone's hotspot every 2 seconds
- ✅ Measures signal strength (RSSI)
- ✅ Sends RSSI to laptop via MQTT

### **ESP8266 Beacon #2**
- ✅ Creates WiFi network: **BEACON_2** (visible reference point)
- ✅ Connects to home WiFi: **Tracker**
- ✅ Scans for your phone's hotspot every 2 seconds
- ✅ Measures signal strength (RSSI)
- ✅ Sends RSSI to laptop via MQTT

### **ESP8266 Beacon #3**
- ✅ Creates WiFi network: **BEACON_3** (visible reference point)
- ✅ Connects to home WiFi: **Tracker**
- ✅ Scans for your phone's hotspot every 2 seconds
- ✅ Measures signal strength (RSSI)
- ✅ Sends RSSI to laptop via MQTT

### **Your Phone**
- ✅ Turn ON WiFi hotspot (name it something you remember)
- ✅ Keep WiFi visible and broadcasting
- ❌ Do NOT connect to BEACON_1/2/3
- ❌ Do NOT connect to "Tracker" WiFi
- ✅ Just broadcast a WiFi signal

### **Your Laptop**
- ✅ Connected to "Tracker" WiFi
- ✅ Receives RSSI data from all 3 beacons
- ✅ Calculates phone position (trilateration)
- ✅ Displays position on dashboard

---

## 🚀 **Setup Steps**

### **Step 1: Update ESP8266 Beacon Code**

You need to update your 3 ESP8266s with new code that scans for your phone.

**New file:** `esp8266_beacon_scanner.ino`

**Instructions:**
1. Open Arduino IDE
2. Open file: `hardware/esp8266_beacon_scanner/esp8266_beacon_scanner.ino`
3. Change these lines for EACH beacon:
   ```cpp
   #define BEACON_ID 1  // Change: 1, 2, 3 for each beacon
   
   const char* stationSSID = "Tracker";  // Your home WiFi name
   const char* stationPassword = "abcdefgh";  // Your home WiFi password
   
   const char* phoneSSID = "Pixel_1234";  // YOUR PHONE HOTSPOT NAME
   // const char* phoneMACAddress = "";  // Or use MAC address
   
   const char* mqtt_server = "10.192.45.65";  // Your laptop IP
   ```

4. Flash to each of 3 ESP8266s:
   - BEACON_ID = 1 → First ESP
   - BEACON_ID = 2 → Second ESP
   - BEACON_ID = 3 → Third ESP

---

### **Step 2: Enable Phone WiFi Hotspot**

On your phone:
1. Settings → Mobile Hotspot / WiFi Sharing
2. Turn ON WiFi Hotspot
3. Note the hotspot name (e.g., "Pixel_1234")
4. Note if it requires a password

---

### **Step 3: Connect Laptop to Home WiFi**

On laptop:
1. WiFi Settings → Connect to "Tracker" network
2. Enter password: "abcdefgh"
3. Note laptop's IP address (example: `10.192.45.65`)

---

### **Step 4: Update Server Code**

Use the new server file that handles beacon scanner mode:

**Run on laptop:**
```bash
python server/main_beacon_scanner.py
```

This server will:
- Listen for RSSI data from all 3 beacons
- Collect RSSI from your phone simultaneously
- Calculate position using trilateration
- Publish position to dashboard

---

### **Step 5: Run Dashboard**

```bash
streamlit run dashboard/app.py
```

Open: `http://localhost:8501`

---

## 📊 **How Positioning Works**

```
BEACON_1 detects phone: -52 dBm ──┐
                                   ├──► Server: "Phone is here!"
BEACON_2 detects phone: -67 dBm ──┤    Position: (2.5m, 1.2m, 0m)
                                   │
BEACON_3 detects phone: -71 dBm ──┘    Shows on dashboard
```

---

## ⚙️ **Configuration Checklist**

- [ ] Changed BEACON_ID for each ESP8266 (1, 2, 3)
- [ ] Updated stationSSID to your home WiFi name
- [ ] Updated stationPassword to your WiFi password
- [ ] Updated phoneSSID to YOUR phone hotspot name
- [ ] Updated mqtt_server IP to your laptop IP
- [ ] Flashed all 3 ESP8266s with beacon_scanner code
- [ ] Phone WiFi hotspot is ON and broadcasting
- [ ] Laptop connected to home WiFi "Tracker"
- [ ] Running: `python server/main_beacon_scanner.py`
- [ ] Running: `streamlit run dashboard/app.py`

---

## 🧪 **Testing**

1. Power on all 3 ESP8266s
2. Turn on phone WiFi hotspot
3. Watch Serial Monitor on each ESP8266 → Should see "PHONE DETECTED!"
4. Check dashboard → Should show your phone's position
5. Move phone around → Position should update automatically

---

## 🎉 **What Makes This Better**

✅ NO manual input (phone scanner was tedious)  
✅ AUTOMATIC scanning every 2 seconds  
✅ REAL data from actual WiFi signals  
✅ CONTINUOUS position updates  
✅ NO need to download WiFi analyzer app  
✅ JUST turn on phone hotspot and it works!

---

## ❓ Troubleshooting

### "ESP8266 can't detect phone"
- Check phone hotspot is enabled
- Make sure phoneSSID matches exactly (case-sensitive)
- Try using MAC address instead of SSID
- Check ESP8266 is connected to "Tracker" WiFi

### "Server not receiving data"
- Check MQTT server is running
- Verify mqtt_server IP is correct
- Check ESP8266s connected to home WiFi
- Look at Serial Monitor output

### "Position is wrong"
- Need at least 3 beacons detecting phone
- Ensure phone hotspot has good range
- Check beacon positions in config/beacons.json

---

## 📝 Files You Need

```
hardware/esp8266_beacon_scanner/esp8266_beacon_scanner.ino  ← Flash to 3 ESPs
server/main_beacon_scanner.py                               ← Run on laptop
dashboard/app.py                                            ← Already working
config/beacons.json                                         ← Beacon positions
```

---

Ready to try? Let me know if you need help with any step! 🎯
