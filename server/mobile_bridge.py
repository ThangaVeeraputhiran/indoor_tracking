"""
Mobile Bridge Server - HTTP API for phone to send RSSI data
Receives RSSI data via HTTP and forwards to MQTT broker
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import paho.mqtt.client as mqtt
import json
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

app = Flask(__name__, static_folder='../mobile_scanner')
CORS(app)

# MQTT client
mqtt_client = mqtt.Client()
mqtt_client.connect("localhost", 1883, 60)
mqtt_client.loop_start()

@app.route('/')
def index():
    """Serve the mobile scanner web interface"""
    return send_from_directory('../mobile_scanner', 'index.html')

@app.route('/api/rssi', methods=['POST'])
def receive_rssi():
    """Receive RSSI data from phone and publish to MQTT"""
    try:
        data = request.json
        logger.info(f"Received RSSI data: {data}")
        
        # Validate data
        if 'scanner_id' not in data or 'rssi_data' not in data:
            return jsonify({'error': 'Missing scanner_id or rssi_data'}), 400
        
        # Publish to MQTT
        topic = "indoor/position/tracking"
        mqtt_client.publish(topic, json.dumps(data))
        logger.info(f"Published to MQTT: {topic}")
        
        return jsonify({'status': 'success', 'message': 'RSSI data received'}), 200
        
    except Exception as e:
        logger.error(f"Error processing RSSI data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/beacons', methods=['GET'])
def get_beacons():
    """Get list of expected beacons"""
    beacons = ['BEACON_1', 'BEACON_2', 'BEACON_3']
    return jsonify({'beacons': beacons}), 200

if __name__ == '__main__':
    # Get laptop's local IP address
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    logger.info(f"Starting Mobile Bridge Server on {local_ip}:5000")
    logger.info(f"Open http://{local_ip}:5000 on your phone's browser")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
