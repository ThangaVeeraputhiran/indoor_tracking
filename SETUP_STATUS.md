# Software Setup Steps Completed ✅

## 1. ✅ Python Installation
- Python 3.11.9 detected and working
- pip upgraded to version 26.0.1

## 2. ✅ Dependencies Installed
All required packages installed:
- paho-mqtt (MQTT client)
- numpy, pandas, scipy (data processing)
- matplotlib, plotly (visualization)
- streamlit (dashboard)
- loguru (logging)
- pytest (testing)

## 3. ⚠️ MQTT Broker - Manual Installation Required

### Option A: Install Mosquitto (Recommended)
1. Download from: https://mosquitto.org/download/
2. Run installer (Windows 64-bit)
3. Start service:
   ```
   net start mosquitto
   ```

### Option B: Use Public MQTT Broker (Testing Only)
Update `config/settings.json`:
```json
{
  "mqtt_broker": "test.mosquitto.org",
  "mqtt_port": 1883
}
```

## 4. Next Steps

### Test Without Hardware (Simulator)
```bash
# Terminal 1: Start Python server
cd "c:\Users\acer\OneDrive\Documents\Indoor position Tracking"
py server/main.py

# Terminal 2: Start simulator (sends fake RSSI data)
py server/simulate_esp32.py

# Terminal 3: Start dashboard
py -m streamlit run dashboard/app.py
```

### With Hardware (After MQTT broker setup)
1. Configure ESP32 WiFi credentials in `hardware/esp32_tracker/esp32_tracker.ino`
2. Upload Arduino code to ESP32
3. Run Python server: `py server/main.py`
4. Run dashboard: `py -m streamlit run dashboard/app.py`

## Current Status
- ✅ Python environment ready
- ✅ All dependencies installed
- ⏳ Need MQTT broker (install Mosquitto manually)
- ⏳ Ready to test with simulator
