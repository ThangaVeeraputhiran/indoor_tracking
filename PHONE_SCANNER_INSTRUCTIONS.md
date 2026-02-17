# 📱 Phone WiFi Scanner - Setup Instructions

## ✅ System is Ready!

Your indoor positioning system is now configured to use **REAL WiFi data** from your 3 ESP8266 beacons!

---

## 📋 Step-by-Step Instructions

### 1️⃣ Make Sure All 3 ESP8266 Beacons Are Powered On
- BEACON_1, BEACON_2, BEACON_3 should be broadcasting WiFi networks
- Check Serial Monitor to verify they're running

### 2️⃣ Connect Your Phone to the Same WiFi as Your Laptop
- Your laptop and phone must be on the **same WiFi network**
- This allows the phone to communicate with the laptop

### 3️⃣ Download a WiFi Analyzer App on Your Phone

**For Android:**
- **WiFi Analyzer** (by farproc) - Recommended
- **WiFi Analyzer** (OpenSignal)
- **Network Analyzer**

**For iPhone:**
- **Network Analyzer**
- **WiFi SweetSpots**
- Use the built-in AirPort Utility app (enable WiFi Scanner in Settings)

### 4️⃣ Open the Mobile Scanner on Your Phone

#### On your phone browser, go to:
```
http://172.29.58.65:5000
```

✅ You should see a purple interface titled "Phone WiFi Scanner"

### 5️⃣ Find the Beacons in WiFi Analyzer App

Open your WiFi Analyzer app and look for these networks:
- **BEACON_1**
- **BEACON_2**  
- **BEACON_3**

Note: They might show up as "ESP_XXXXXX" if not configured as Access Points. Look for the 3 ESP8266 devices.

### 6️⃣ Read RSSI Values

In the WiFi Analyzer app, you'll see signal strength values like:
- **-45 dBm** (very strong, close to beacon)
- **-65 dBm** (medium strength)
- **-85 dBm** (weak, far from beacon)

**Closer to beacon = higher number (e.g., -40)**  
**Farther from beacon = lower number (e.g., -90)**

### 7️⃣ Enter RSSI Values in Mobile Scanner

1. Read RSSI for **BEACON_1** from WiFi Analyzer
2. Enter it in the "BEACON_1" field (e.g., `-65`)
3. Repeat for **BEACON_2** and **BEACON_3**
4. Tap **"Send Position Data"**

✅ You should see "Position data sent successfully!"

### 8️⃣ View Your Position on Dashboard

1. The dashboard (Streamlit) should now show your phone's position
2. **This is REAL data** from the WiFi beacons (not fake!)
3. Move your phone around and update the RSSI values to see position change

---

## 🔄 Auto-Send Mode (Optional)

- Enable "Auto-send every X seconds" checkbox
- Set interval (2-5 seconds recommended)
- Keep WiFi Analyzer open and update values manually as you move

---

## 🎯 Tips for Better Accuracy

1. **Stand in different locations** and send data
2. **Wait a few seconds** for WiFi signals to stabilize before reading RSSI
3. **Keep line-of-sight** to beacons when possible (less walls = better signal)
4. **Update all 3 values** each time you move
5. The system uses **filtering** to smooth out position jumps

---

## 🔍 Troubleshooting

### "Cannot connect to server"
- Make sure phone and laptop are on the **same WiFi**
- Check laptop's firewall settings (allow port 5000)
- Try `http://localhost:5000` if testing on laptop

### "Can't see BEACON_1/2/3 in WiFi Analyzer"
- ESP8266 beacons might not be in AP mode
- Check Serial Monitor on each beacon
- They should show "AP Running: YES"
- Try searching for WiFi networks starting with "ESP_"

### "Position is way off"
- RSSI values need calibration
- Make sure you're entering **negative values** (e.g., -60, not 60)
- System works best with at least 3 beacons visible
- Accuracy improves after sending data from multiple locations

### "Dashboard not updating"
- Make sure the MQTT server (`python server/main.py`) is running
- Check dashboard is connected to MQTT
- Look for "Messages received: X" counter increasing

---

## 📊 What's Running?

You should have **3 terminals open**:

1. **MQTT Server**: `python server/main.py`
   - Receives RSSI data
   - Calculates position using trilateration
   
2. **Mobile Bridge**: `python server/mobile_bridge.py`
   - Web server on port 5000
   - Receives data from phone → sends to MQTT
   
3. **Dashboard**: `streamlit run dashboard/app.py`
   - Visualizes your position in real-time
   - Shows 3D room with beacons

---

## 🎉 You're Using REAL Data Now!

**Before**: Simulator was generating fake random RSSI → positions jumped randomly

**Now**: Your phone reads actual WiFi signal strength from 3 ESP8266 beacons → real position tracking!

---

## 📱 When You Get the 4th ESP8266 (in 2 days)

You can flash it with `esp8266_scanner.ino` to create an **automatic scanner** that:
- Continuously scans for all 3 beacons
- Measures RSSI automatically
- Sends data to MQTT every 2 seconds
- No manual input needed!

This will be much more convenient than manual phone scanning.

---

## ⚙️ Current System Status

✅ **3 ESP8266 beacons** - Broadcasting WiFi (BEACON_1/2/3)  
✅ **Phone scanner** - Manual RSSI input via web interface  
✅ **MQTT Server** - Processing position calculations  
✅ **Dashboard** - Real-time 3D visualization  
✅ **NO FAKE DATA** - Only real WiFi measurements  

---

Have fun testing your indoor positioning system! 🎯📍
