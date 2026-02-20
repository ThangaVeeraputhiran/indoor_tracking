"""
Python Server for Indoor Position Tracking (Beacon Scanner Mode)
Receives RSSI data from multiple ESP8266 beacons that scan for phone
"""
import json
import paho.mqtt.client as mqtt
from datetime import datetime
from positioning.mean_estimator import MeanEstimator
from data.collector import DataCollector
from data.storage import BeaconStorage
from utils.config import Config
from utils.logger import setup_logger
from collections import defaultdict
import time
from pathlib import Path

logger = setup_logger(__name__)


class BeaconScannerServer:
    def __init__(self):
        """Initialize the position tracking server for beacon scanner mode"""
        self.config = Config()
        self.estimator = MeanEstimator(
            rssi_reference=self.config.get('rssi_reference', -59),
            path_loss_exponent=self.config.get('path_loss_exponent', 2.7),
            filter_window_size=self.config.get('filter_window_size', 10),
        )
        self.collector = DataCollector()
        config_path = Path(__file__).resolve().parents[1] / "config" / "beacons.json"
        self.beacon_storage = BeaconStorage(str(config_path))
        
        # Load beacon positions
        beacon_positions = self.beacon_storage.load_beacons()
        self.estimator.set_beacon_positions(beacon_positions)
        
        # Buffer to collect RSSI from multiple beacons
        self.phone_rssi_buffer = defaultdict(lambda: {
            'rssi_data': {},
            'rssi_ts': {},
            'last_update': 0,
            'mac_address': ''
        })
        
        # Timeout for collecting data from all beacons (seconds)
        self.collection_timeout = 5
        
        # Setup MQTT client
        self.mqtt_client = mqtt.Client()
        self.mqtt_client.on_connect = self.on_connect
        self.mqtt_client.on_message = self.on_message
        
        logger.info("Beacon Scanner Server initialized")
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback when connected to MQTT broker"""
        if rc == 0:
            logger.info("Connected to MQTT broker")
            topic = self.config.get('mqtt_topic', 'indoor/position/tracking')
            client.subscribe(topic)
            logger.info(f"Subscribed to topic: {topic}")
        else:
            logger.error(f"Failed to connect to MQTT broker, return code {rc}")
    
    def on_message(self, client, userdata, msg):
        """Callback when message received from beacon"""
        try:
            # Parse JSON payload
            payload = json.loads(msg.payload.decode())
            print("RAW MQTT:", payload)  # Debug: print every raw MQTT message
            
            # Detect message type
            if 'beacon_id' in payload and 'device_id' in payload:
                # New format: Beacon scanning for device
                self.handle_beacon_scan(payload, client)
            elif 'beacon_id' in payload and 'phone_mac' in payload:
                # Old format: Beacon scanning for phone (legacy)
                self.handle_beacon_scan(payload, client)
            elif 'scanner_id' in payload or 'beacons' in payload:
                # Old format: Scanner scanning for beacons
                self.handle_scanner_mode(payload, client)
            else:
                logger.warning(f"Unknown message format: {payload}")
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
    
    def handle_beacon_scan(self, payload, client):
        """Handle data from beacons that scan for device"""
        beacon_id = payload.get('beacon_id', 'unknown')
        
        # Support both device_id (new) and phone_mac (legacy)
        device_id = payload.get('device_id', payload.get('phone_mac', 'unknown'))
        device_mac = payload.get('device_mac', payload.get('phone_mac', 'unknown'))
        rssi = payload.get('rssi', 0)
        
        logger.info(f"Beacon {beacon_id} detected device {device_id}: {rssi} dBm")
        
        # Store RSSI from this beacon
        buffer = self.phone_rssi_buffer[device_id]
        buffer['rssi_data'][beacon_id] = rssi
        buffer['rssi_ts'][beacon_id] = time.time()
        buffer['last_update'] = time.time()
        buffer['mac_address'] = device_id
        
        # Check if we have enough beacons to calculate position
        min_beacons = self.config.get('min_beacons_required', 3)
        
        current_time = time.time()
        fresh_rssi = {
            bid: rssi
            for bid, rssi in buffer['rssi_data'].items()
            if current_time - buffer['rssi_ts'].get(bid, 0) <= self.collection_timeout
        }

        if len(fresh_rssi) >= min_beacons:
            # Calculate position
            position = self.estimator.estimate_position(fresh_rssi)
            
            if position:
                logger.info(f"[Device {device_id}] Position: x={position['x']:.2f}m, y={position['y']:.2f}m, z={position['z']:.2f}m")
                logger.info(f"   Based on beacons: {list(fresh_rssi.keys())}")
                
                # Store position data
                self.collector.store_position(position, scanner_id=device_id)
                
                # Publish position back to MQTT
                position_msg = {
                    'scanner_id': device_id,
                    'device_id': device_id,
                    'timestamp': datetime.now().isoformat(),
                    'position': position,
                    'beacons_used': list(fresh_rssi.keys()),
                    'rssi_values': fresh_rssi
                }
                
                try:
                    result = client.publish("indoor/position/result", json.dumps(position_msg))
                    if result.rc == mqtt.MQTT_ERR_SUCCESS:
                        logger.info(f"✅ Published position to MQTT")
                    else:
                        logger.error(f"Failed to publish: {result.rc}")
                except Exception as pub_err:
                    logger.error(f"Error publishing to MQTT: {pub_err}")
                
                # Clear buffer after successful position calculation
                # But keep data for a short time in case more beacons report
                # buffer['rssi_data'] = {}
            else:
                logger.warning(f"Could not estimate position for {device_id}")
        else:
            logger.info(f"Received data from {device_id}: {len(fresh_rssi)} beacons (need at least {min_beacons})")
    
    def handle_scanner_mode(self, payload, client):
        """Handle data from scanner scanning for beacons (old mode)"""
        # Support both 'device_id' and 'scanner_id'
        device_id = payload.get('device_id', payload.get('scanner_id', 'unknown'))
        scanner_id = payload.get('scanner_id', device_id)
        beacons = payload.get('beacons', [])
        
        logger.info(f"Received data from scanner {scanner_id}: {len(beacons)} beacons")
        
        # Convert to RSSI dictionary
        rssi_data = {}
        for beacon in beacons:
            address = beacon['address']
            rssi = beacon['rssi']
            rssi_data[address] = rssi
        
        # Estimate position
        position = self.estimator.estimate_position(rssi_data)
        
        if position:
            logger.info(f"[{scanner_id}] Position: x={position['x']:.2f}m, y={position['y']:.2f}m, z={position['z']:.2f}m")
            
            # Store position data
            self.collector.store_position(position, scanner_id=scanner_id)
            
            # Publish position back to MQTT
            position_msg = {
                'scanner_id': scanner_id,
                'device_id': device_id,
                'timestamp': datetime.now().isoformat(),
                'position': position
            }
            
            try:
                result = client.publish("indoor/position/result", json.dumps(position_msg))
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    logger.info(f"✅ Published to MQTT")
                else:
                    logger.error(f"Failed to publish: {result.rc}")
            except Exception as pub_err:
                logger.error(f"Error publishing to MQTT: {pub_err}")
        else:
            logger.warning(f"[{scanner_id}] Could not estimate position")
    
    def cleanup_old_data(self):
        """Remove old RSSI data from buffer"""
        current_time = time.time()
        phones_to_remove = []
        
        for phone_mac, buffer in self.phone_rssi_buffer.items():
            if current_time - buffer['last_update'] > self.collection_timeout:
                phones_to_remove.append(phone_mac)
        
        for phone_mac in phones_to_remove:
            logger.info(f"Clearing old data for {phone_mac}")
            del self.phone_rssi_buffer[phone_mac]
    
    def start(self):
        """Start the MQTT server"""
        broker_address = self.config.get('mqtt_broker', 'localhost')
        broker_port = self.config.get('mqtt_port', 1883)
        
        logger.info(f"Connecting to MQTT broker at {broker_address}:{broker_port}")
        logger.info("Server Mode: BEACON SCANNER (beacons scan for phone)")
        
        try:
            self.mqtt_client.connect(broker_address, broker_port, 60)
            logger.info("Starting MQTT loop...")
            
            # Start loop with periodic cleanup
            self.mqtt_client.loop_start()
            
            # Keep running and periodically cleanup old data
            while True:
                time.sleep(10)
                self.cleanup_old_data()
                
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            self.mqtt_client.loop_stop()
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
    
    def stop(self):
        """Stop the server"""
        self.mqtt_client.disconnect()
        logger.info("Server stopped")


def main():
    """Main function"""
    server = BeaconScannerServer()
    
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("Shutting down server...")
        server.stop()


if __name__ == "__main__":
    main()
