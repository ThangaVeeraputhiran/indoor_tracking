# 🎯 Accuracy Optimization Guide

## Current Setup Status

✅ **Beacons elevated at z=2.5m** (optimal)  
✅ **3-beacon triangle geometry** (valid)  
✅ **Convergence detection** (added)  
✅ **RSSI calibration wizard** (ready to use)  

---

## Phase 1: Foundation Accuracy (DO FIRST)

### **1. Precise RSSI Calibration** ⚠️ CRITICAL

This is the #1 factor for accuracy. Wrong RSSI parameters → wrong distances → wrong position.

**What you need:**
- Measure RSSI at **exactly 1m, 2m, 3m** from each beacon
- Use a tape measure or know the exact distance
- Record 5+ readings at each distance
- Average them out

**Steps:**
1. Place DEVICE_1 at **exactly 1 meter** from BEACON_1
2. Open Serial Monitor on BEACON_1 (115200 baud)
3. Note RSSI value (e.g., -45 dBm)
4. In dashboard sidebar → "🔧 RSSI Calibration"
5. Input: Distance=1.0m, RSSI=-45
6. Click "📝 Record Measurement"
7. **Repeat 5 times** at same 1m distance
8. Move to 2m, repeat 5 times
9. Move to 3m, repeat 5 times
10. Click "🧮 Calculate Calibration"
11. Click "💾 Save Calibration"

**Expected Results:**
- `reference_rssi`: -40 to -50 dBm
- `path_loss_exponent`: 2.0 to 3.5
- If very different → Something is wrong, redo measurements

---

### **2. Verify Beacon Triangle Geometry**

Dashboard → "🔍 Diagnostics" tab

Check:
```
✅ 3 beacons forming valid triangle
✅ Minimum spacing: 2+ meters between beacons  
✅ No 2 beacons too close (<2m)
✅ Not collinear (not in a straight line)
```

**Current geometry:**
- BEACON_1 to BEACON_2: 6.1m ✅
- BEACON_2 to BEACON_3: 6.76m ✅  
- BEACON_3 to BEACON_1: 6.1m ✅
→ Good equilateral-ish triangle

---

### **3. Verify All 3 Beacons Detecting Device**

**Check server logs:**
```
Beacon BEACON_1 detected device DEVICE_1: -52 dBm
Beacon BEACON_2 detected device DEVICE_1: -67 dBm
Beacon BEACON_3 detected device DEVICE_1: -71 dBm
```

If any beacon missing → **Device too weak or out of range**

Solution:
- Move device closer to beacon
- Check ESP8266 power output (should be 20.5 dBm)
- Check for RF interference (microwave, router)

---

## Phase 2: Runtime Accuracy (AFTER calibration)

### **4. Check Diagnostic Metrics**

Dashboard → "🔍 Diagnostics" tab

**Every 5 seconds while device is stationary, verify:**
```
✅ Distance to BEACON_1: ~X meters (should be consistent ±0.5m)
✅ Distance to BEACON_2: ~Y meters (should stabilize)
✅ Distance to BEACON_3: ~Z meters (should stabilize)
✅ Green checkmark: "Position is INSIDE beacon triangle"
✅ Position on map: Stays roughly same spot (not jumping around)
```

**If position jumps around:**
- RSSI calibration is wrong → Recalibrate
- WiFi interference → Change WiFi channel
- Device too weak → Move closer to beacons

---

### **5. Test Known Positions**

Move device to specific locations and verify accuracy:

**Test 1: Room Center**
- Place DEVICE_1 at room center (roughly 3m, 3m)
- Dashboard should show close to (3.0, 3.0)
- Accept ±0.5m error

**Test 2: Near Each Beacon**
- Move DEVICE_1 next to BEACON_1
- Dashboard should show near (0, 0)
- Check if position is accurate

**Test 3: Diagonal Corner**
- Move to far corner from BEACON_1
- Should show high X, high Y values
- Check accuracy

**Success Criteria:**
- ✅ Repeatable: Same position = same reading each time
- ✅ Smooth: Position changes gradually, not jump 1m suddenly
- ✅ Centered: Error is random, not systematically offset
- ✅ Consistent: ±1-2 meters throughout room

---

## Phase 3: Fine-Tuning (IF accuracy still not good enough)

### **6. Adjust RSSI Calibration Parameters Manually**

If calculated parameters seem wrong:

**In dashboard sidebar → "🔧 RSSI Calibration":**
- Note the calculated `reference_rssi` and `path_loss_exponent`
- If too extreme (e.g., -10 dBm or 10 exponent) → Data collection error
- Recalibrate more carefully

**Manual tuning (advanced):**
- Lower `path_loss_exponent` → Longer range (if distances too short)
- Higher `path_loss_exponent` → Shorter range (if distances too long)
- Adjust `reference_rssi` → Shift all distances up/down

---

### **7. Check for Environmental Factors**

**RF Interference:**
- WiFi router near beacons? → Move away 2+ meters
- Microwave running? → Turn off during testing
- Many WiFi networks in area? → Change ESP8266 channel

**Multipath & Reflections:**
- Metal objects near beacons? → Move away
- Concrete/brick walls? → Position beacons away from walls
- Water (aquarium, plants)? → Can degrade signal

**Device factors:**
- DEVICE_1 using high power output? → Check power setting
- Battery low? → Recharge if battery-powered
- WiFi module damaged? → Try different ESP8266

---

## Expected Accuracy

### **With Good Calibration:**
- ✅ **RSSI error < 10%:** ~±0.3m accuracy
- ✅ **RSSI error 10-20%:** ~±0.5-1.0m accuracy
- ✅ **RSSI error > 20%:** ~±2-5m accuracy

### **Current System:**
- Typical accuracy: **±1-2 meters** (industry standard for WiFi RSSI)
- Can achieve **±0.5m** with perfect conditions
- Cannot achieve < ±0.5m with RSSI alone (hardware limitation)

---

## Accuracy Troubleshooting

| Symptom | Cause | Solution |
|---------|-------|----------|
| Position jumps 1m+ suddenly | RSSI spike/dropout | Recalibrate, reduce filter window |
| Position always offset by 1m in one direction | Systematic error in calibration | Verify measurements at 1m/2m/3m |
| Position drifts over time | Temperature drift in ESP8266 | More frequent calibration |
| Position outside beacon triangle | Device far away or weak signal | Move closer, check power |
| Distances 0.08m or 91m | RSSI model catastrophically wrong | Redo calibration completely |
| Position stuck at centroid | Trilateration convergence failure | Check all 3 beacons detecting |

---

## Quick Accuracy Checklist

- [ ] RSSI calibrated at 1m, 2m, 3m (5+ readings each)
- [ ] Calibration parameters reasonable (-40 to -50 rssi_ref, 2.0-3.5 exponent)
- [ ] All 3 beacons detecting DEVICE_1 (check server logs)
- [ ] Position inside beacon triangle (green checkmark)
- [ ] Position stable ±1m when device stationary
- [ ] Distances to beacons reasonable (1-15m range)
- [ ] No RF interference (WiFi channel clear)
- [ ] Testing at multiple known positions (passed)
- [ ] Device power at 20.5 dBm (check ESP8266 serial)

---

## Commands for Testing

**Server logs (look for accuracy issues):**
```powershell
# Terminal 2:
python server/main_beacon_scanner.py

# Watch for:
# - "Poor convergence: Cost=XX.X"  → RSSI model wrong
# - "Position outside triangle" → Geometry wrong or device too far
# - Distance calculations
```

**Beacon Serial Monitor** (115200 baud):
```
Scanning for device...
DEVICE DETECTED!
  RSSI: -52 dBm ← Should be normal range (-40 to -90)
```

**Dashboard Diagnostics:**
```
Distance: 2.5m, 3.1m, 2.8m ← Should be similar if device near center
Position: (3.0, 3.1) ← Should match where you place device
```

---

## Next Steps

1. **Flash all 4 ESP8266s** with final code
2. **Power on and verify MQTT** connection
3. **Calibrate RSSI carefully** (1m, 2m, 3m measurements)
4. **Test at known positions** (center, corners, edges)
5. **Record accuracy metrics** (±X meters at each location)
6. **Fine-tune if needed** (adjust parameters)
7. **Ready for motion detection** (Phase 2)

---

**Accuracy is achievable!** The key is proper RSSI calibration. Spend time on that and accuracy will be ±1-2m consistently.
