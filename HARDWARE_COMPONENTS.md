# Hardware Components Required

## Core Components

| Component | Quantity | Purpose | Estimated Cost |
|-----------|----------|---------|-----------------|
| **ESP32 Microcontroller** | 4 | 1 mobile scanner + 3 beacons | $40-120 |
| **USB Micro-B Cable** | 2-4 | Programming ESP32s | $10-20 |
| **USB Power Adapter (5V/2A)** | 3-4 | Power beacons & scanner | $15-40 |
| **WiFi Router** | 1 | Network connectivity | Already have |
| **Laptop/Desktop** | 1 | Server, MQTT, Dashboard | Already have |
| **MQTT Broker (Mosquitto)** | 1 | Message broker | Free (software) |

---

## Detailed Component Breakdown

### 1. **ESP32 Microcontrollers (4 Units)**

**What it is:** Microcontroller with WiFi & Bluetooth

**Specifications:**
- **Model:** ESP32-WROOM-32 or ESP32-DevKit
- **Processor:** Dual-core 32-bit Xtensa
- **WiFi:** 802.11 b/g/n
- **Bluetooth:** BLE 4.2 (5.0 optional)
- **RAM:** 520 KB SRAM
- **Flash:** 4 MB (16 MB recommended)
- **Pins:** GPIO pins for future expansion

**Where to buy:**
- Amazon, AliExpress, Amazon India
- Cost: ~$8-15 per unit in bulk
- **Buy:** 4 units for $32-60

**Used for:**
- ESP32 #1: Mobile scanner (SCANNER_1)
- ESP32 #2: Beacon #1 (fixed)
- ESP32 #3: Beacon #2 (fixed)
- ESP32 #4: Beacon #3 (fixed)

---

### 2. **USB Micro-B Cables (2-4 Units)**

**What it is:** Cable to program and power ESP32

**Specifications:**
- **Type:** USB Micro-B
- **Length:** 1-2 meters recommended
- **Data-capable:** Yes (not charge-only)
- **Current:** 2A minimum

**Where to buy:**
- Local electronics store or Amazon
- Cost: ~$2-5 per cable
- **Buy:** 2-4 cables for $5-20

**Used for:**
- Programming ESP32s via Arduino IDE
- Powering devices during development
- Testing & debugging

---

### 3. **USB Power Adapters (3-4 Units, 5V/2A)**

**What it is:** Wall power supply for ESP32s

**Specifications:**
- **Input:** 100-240V AC (worldwide)
- **Output:** 5V DC / 2A minimum
- **Connector:** USB-A or USB-C (match your cables)
- **Features:** Overcharge protection recommended

**Where to buy:**
- Any electronics store
- Amazon, local shops
- Old phone chargers often work
- Cost: ~$3-10 per adapter
- **Buy:** 3-4 adapters for $10-40

**Used for:**
- **Beacon 1, 2, 3:** Continuous power (must stay on)
- **Scanner 1:** Continuous or battery-powered option later

**Note:** Beacons must be powered 24/7 (they're fixed). Scanner can be battery-powered later if needed.

---

### 4. **WiFi Router**

**What it is:** Wireless network for ESP32 communication

**Requirements:**
- 2.4GHz band (ESP32 full support)
- 5GHz optional (not fully supported on ESP32)
- Standard home/office WiFi
- Same network as laptop

**You already have:** ✅ Your current home WiFi router

**Cost:** $0 (you have it)

---

### 5. **Laptop/Desktop (Python Server)**

**What it is:** Runs MQTT broker, position server, and dashboard

**Requirements:**
- Windows/Mac/Linux OS
- Python 3.11+ installed ✅ (you have)
- Network connection to WiFi
- Mosquitto MQTT Broker ✅ (installed)
- 4GB RAM minimum

**You already have:** ✅ Your current laptop

**Cost:** $0 (you have it)

---

## Optional/Future Components

| Component | Purpose | Cost | Priority |
|-----------|---------|------|----------|
| **Battery Pack (5V)** | Mobile scanner power | $10-30 | Medium |
| **3D Printed Case** | Protect ESP32s | $5-15 | Low |
| **Mount/Brackets** | Fix beacons to walls | $5-20 | Low |
| **RTC Module** | Accurate timestamps | $3-5 | Low |
| **Enclosure** | Weather protection | $10-20 | Low |

---

## Total Cost Estimate (Option A Setup)

| Category | Cost |
|----------|------|
| **4x ESP32** | $32-60 |
| **2-4x USB Cables** | $5-20 |
| **3-4x Power Adapters** | $10-40 |
| **WiFi Router** | $0 (have it) |
| **Laptop** | $0 (have it) |
| **MQTT Broker** | $0 (free software) |
| **Total** | **$47-120** |

---

## Shopping List (Ready to Buy)

```
Essential:
☐ 4x ESP32-WROOM-32 DevKit
☐ 4x USB Micro-B Cables (data-capable)
☐ 4x USB Power Adapters (5V/2A)

Optional (Nice to Have):
☐ Extra ESP32 (5th - for future SCANNER_2)
☐ Battery pack (5V/20000mAh) - for mobile scanner
☐ Small mounting brackets
☐ Cable organizers
```

---

## Installation Location Plan

```
Room Setup (Example):

┌─────────────────────────────────────────┐
│  Beacon #1 (Corner)                      │
│  ESP32 + USB Adapter (powered 24/7)      │
│                                          │
│  ┌──────────────────────────────────┐   │
│  │   SCANNER_1 (Mobile, Person)     │   │
│  │   (Can be battery-powered)       │   │
│  │                                  │   │
│  │               Beacon #2 (Corner) │   │
│  │               USB Powered        │   │
│  │                                  │   │
│  │                                  │   │
│  │            Beacon #3 (Corner)    │   │
│  │            USB Powered           │   │
│  └──────────────────────────────────┘   │
│                                          │
│  Server: Laptop (connected to WiFi)     │
│  Powers everything via USB               │
└─────────────────────────────────────────┘

All devices on same WiFi network
Beacons in fixed positions
Scanner carried by person
```

---

## Next Steps

1. **Procure Components**
   - Order 4x ESP32 boards
   - Get USB cables if needed
   - Get power adapters (or use existing phone chargers)

2. **Prepare Environment**
   - Install Arduino IDE (https://www.arduino.cc/en/software)
   - Add ESP32 board support
   - Install PubSubClient & ArduinoJson libraries

3. **Hardware Setup**
   - Test USB connections with your laptop
   - Flash each ESP32 with appropriate code
   - Set up beacon positions

4. **Deploy**
   - Power on all devices
   - Verify WiFi connectivity
   - Check MQTT broker status
   - Launch server & dashboard

---

## Where to Buy

### Online (Fast Shipping)
- **Amazon:** ESP32 kits, cables, adapters
- **AliExpress/eBay:** Cheaper but slower
- **Local Suppliers:** Same-day pickup

### Local (Immediate)
- **Electronics Store:** Often have ESP32s
- **Computer Shops:** USB cables, adapters
- **Thrift Stores:** Used power adapters (check amperage)

---

## Reusing Components

**You can use:**
- ✅ Old Android phone USB chargers (5V)
- ✅ Old micro-USB cables (if data-capable)
- ✅ Any 802.11 WiFi router
- ✅ Your existing laptop
- ✅ Free open-source software

**Minimizes cost while maintaining full functionality!**

---

## Questions?

**Do you have:**
- ❓ Old USB cables at home?
- ❓ Spare phone chargers (5V)?
- ❓ Preference for where to buy ESP32s?
- ❓ Timeline for procurement?

Let me know and I can help optimize your shopping list!
