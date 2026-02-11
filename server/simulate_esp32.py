"""
ESP32 Simulator - publishes mock RSSI data to MQTT
Use this to validate the Python server and dashboard without hardware.

Multi-Scanner Support:
Enable MULTI_SCANNER_MODE to simulate multiple scanners at different positions.
Each scanner publishes its own RSSI data to the same MQTT topic.
"""
import json
import random
import time
from pathlib import Path
import paho.mqtt.client as mqtt

# ===== CONFIGURATION =====
# Set to True to simulate multiple scanners at different positions
MULTI_SCANNER_MODE = False

# Number of scanners to simulate (only used if MULTI_SCANNER_MODE = True)
NUM_SCANNERS = 2

# Scanner positions for realistic simulation (x, y, z) in meters
SCANNER_POSITIONS = [
    (2.5, 2.5, 1.5),    # Scanner 1: center-left
    (7.5, 7.5, 1.5),    # Scanner 2: center-right
]


def load_config():
    config_path = Path("config/settings.json")
    if config_path.exists():
        return json.loads(config_path.read_text())
    return {
        "mqtt_broker": "localhost",
        "mqtt_port": 1883,
        "mqtt_topic": "indoor/position/tracking"
    }


def load_beacons():
    beacons_path = Path("config/beacons.json")
    if not beacons_path.exists():
        return []
    data = json.loads(beacons_path.read_text())
    return data.get("beacons", [])


def calculate_realistic_rssi(beacon_pos, scanner_pos):
    """
    Calculate RSSI based on distance between beacon and scanner
    Using log-distance path loss model
    """
    # Calculate Euclidean distance
    dx = beacon_pos["position"]["x"] - scanner_pos[0]
    dy = beacon_pos["position"]["y"] - scanner_pos[1]
    dz = beacon_pos["position"]["z"] - scanner_pos[2]
    distance = (dx**2 + dy**2 + dz**2) ** 0.5
    
    # Log-distance path loss model: RSSI = RSSI_ref - 10*n*log10(d)
    rssi_ref = -59  # dBm at 1 meter
    path_loss_exponent = 2.0
    calculated_rssi = rssi_ref - 10 * path_loss_exponent * (distance if distance > 0 else 0.1)
    
    # Add some random noise ±3 dBm
    noise = random.uniform(-3, 3)
    return int(calculated_rssi + noise)


def build_payload(beacons, scanner_id="SCANNER_1", scanner_pos=None):
    """
    Build MQTT payload
    
    Args:
        beacons: List of beacon configs
        scanner_id: Identifier for this scanner
        scanner_pos: Tuple (x, y, z) for realistic RSSI calculation
    """
    payload = {
        "scanner_id": scanner_id,
        "device_id": scanner_id,  # Keep for backward compatibility
        "timestamp": int(time.time() * 1000),
        "beacons": []
    }

    for b in beacons:
        # Calculate realistic RSSI if position provided, otherwise random
        if scanner_pos:
            rssi = calculate_realistic_rssi(b, scanner_pos)
        else:
            # Simulate RSSI between -90 and -45 dBm
            rssi = random.randint(-90, -45)
        
        payload["beacons"].append({
            "address": b["address"],
            "rssi": rssi
        })

    return payload


def main():
    config = load_config()
    beacons = load_beacons()

    broker = config.get("mqtt_broker", "localhost")
    port = config.get("mqtt_port", 1883)
    topic = config.get("mqtt_topic", "indoor/position/tracking")

    client = mqtt.Client()
    client.connect(broker, port, 60)

    print(f"Publishing to {broker}:{port} on topic '{topic}'")
    
    if MULTI_SCANNER_MODE:
        print(f"Multi-Scanner Mode: Simulating {NUM_SCANNERS} scanners")
    else:
        print("Single-Scanner Mode: Simulating 1 scanner")

    try:
        while True:
            if MULTI_SCANNER_MODE:
                # Simulate multiple scanners
                for i in range(NUM_SCANNERS):
                    scanner_id = f"SCANNER_{i+1}"
                    scanner_pos = SCANNER_POSITIONS[i] if i < len(SCANNER_POSITIONS) else (5, 5, 1.5)
                    payload = build_payload(beacons, scanner_id=scanner_id, scanner_pos=scanner_pos)
                    client.publish(topic, json.dumps(payload))
                    print(f"[{scanner_id}] {payload}")
            else:
                # Simulate single scanner
                payload = build_payload(beacons, scanner_id="SCANNER_1")
                client.publish(topic, json.dumps(payload))
                print(f"Sent: {payload}")
            
            time.sleep(2)
    except KeyboardInterrupt:
        print("Simulator stopped")


if __name__ == "__main__":
    main()

