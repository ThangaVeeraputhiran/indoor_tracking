"""
Python Server for Indoor Position Tracking
Receives RSSI data from ESP32 via MQTT and estimates position
"""
import json
import paho.mqtt.client as mqtt
from datetime import datetime
from positioning.mean_estimator import MeanEstimator
from data.collector import DataCollector
from data.storage import BeaconStorage
from utils.config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


class PositionServer:
    def __init__(self):
        # Aggregation buffer: {device_id: {beacon_id: (rssi, timestamp)}}
        self.agg_buffer = {}
        self.agg_window_ms = 3000  # 3 seconds window for aggregation
        """Initialize the position tracking server"""
        self.config = Config()
        self.estimator = MeanEstimator(
            rssi_reference=self.config.get('rssi_reference', -59),
            path_loss_exponent=self.config.get('path_loss_exponent', 2.0),
            filter_window_size=self.config.get('filter_window_size', 10),
        )
        self.collector = DataCollector()
        self.beacon_storage = BeaconStorage()
        
        # Load beacon positions
        beacon_positions = self.beacon_storage.load_beacons()
        self.estimator.set_beacon_positions(beacon_positions)
        
        # Setup MQTT client
        self.mqtt_client = mqtt.Client()
        self.mqtt_client.on_connect = self.on_connect
        self.mqtt_client.on_message = self.on_message
        
        logger.info("Position Server initialized")
    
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
        """Callback when message received from ESP32/ESP8266 beacon"""
        try:
            payload = json.loads(msg.payload.decode())
            device_id = payload.get('device_id', payload.get('scanner_id', 'unknown'))
            beacon_id = payload.get('beacon_id', payload.get('scanner_id', 'unknown'))
            rssi = payload.get('rssi')
            timestamp = payload.get('timestamp', 0)
            now = int(datetime.now().timestamp() * 1000)

            # Aggregate per device
            buf = self.agg_buffer.setdefault(device_id, {})
            buf[beacon_id] = (rssi, now)

            # Remove stale beacons (older than window)
            to_del = [b for b, (_, t) in buf.items() if now - t > self.agg_window_ms]
            for b in to_del:
                del buf[b]

            logger.info(f"Aggregated {len(buf)} beacons for {device_id}")

            if len(buf) >= 3:
                # Prepare RSSI dict for estimator
                rssi_data = {b: v[0] for b, v in buf.items()}
                position = self.estimator.estimate_position(rssi_data)
                if position:
                    logger.info(f"[{device_id}] Position: x={position['x']:.2f}m, y={position['y']:.2f}m, z={position['z']:.2f}m")
                    self.collector.store_position(position, scanner_id=device_id)
                    position_msg = {
                        'scanner_id': device_id,
                        'device_id': device_id,
                        'timestamp': datetime.now().isoformat(),
                        'position': position
                    }
                    try:
                        result = client.publish("indoor/position/result", json.dumps(position_msg))
                        if result.rc == mqtt.MQTT_ERR_SUCCESS:
                            logger.info(f"✅ Published to MQTT: x={position['x']:.2f}, y={position['y']:.2f}, z={position['z']:.2f}")
                        else:
                            logger.error(f"Failed to publish: {result.rc}")
                    except Exception as pub_err:
                        logger.error(f"Error publishing to MQTT: {pub_err}")
                else:
                    logger.warning(f"[{device_id}] Could not estimate position - insufficient beacons")
                # Clear buffer for this device after position estimate
                self.agg_buffer[device_id] = {}
            else:
                logger.warning(f"[{device_id}] Not enough beacons for trilateration: {len(buf)}")
        except Exception as e:
            logger.error(f"Error processing message: {e}")
    
    def start(self):
        """Start the MQTT server"""
        broker_address = self.config.get('mqtt_broker', '10.251.60.65')
        broker_port = self.config.get('mqtt_port', 1883)
        
        logger.info(f"Connecting to MQTT broker at {broker_address}:{broker_port}")
        
        try:
            self.mqtt_client.connect(broker_address, broker_port, 60)
            logger.info("Starting MQTT loop...")
            self.mqtt_client.loop_forever()
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
    
    def stop(self):
        """Stop the server"""
        self.mqtt_client.disconnect()
        logger.info("Server stopped")


def main():
    """Main function"""
    server = PositionServer()
    
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("Shutting down server...")
        server.stop()


if __name__ == "__main__":
    main()
