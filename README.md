# Indoor Position Tracking System

## Overview
Indoor positioning system based on Bluetooth RSSI (Received Signal Strength Indicator) mean estimator for evacuation supervision applications.

## Project Structure
```
Indoor position Tracking/
├── src/
│   ├── main.py                 # Main application entry point
│   ├── bluetooth/              # Bluetooth scanning and RSSI collection
│   │   ├── scanner.py
│   │   └── beacon.py
│   ├── positioning/            # Position estimation algorithms
│   │   ├── rssi_processor.py
│   │   ├── mean_estimator.py
│   │   └── trilateration.py
│   ├── data/                   # Data management
│   │   ├── collector.py
│   │   └── storage.py
│   ├── ui/                     # User interface
│   │   └── dashboard.py
│   └── utils/                  # Utility functions
│       ├── config.py
│       └── logger.py
├── config/
│   └── settings.json           # Configuration settings
├── data/
│   ├── beacons.json           # Beacon positions and IDs
│   └── logs/                  # Log files
├── tests/                      # Unit tests
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Features
- Bluetooth beacon scanning
- RSSI signal processing and filtering
- Position estimation using mean estimator
- Real-time tracking
- Data logging and visualization

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
python src/main.py
```

## Based on Research Paper
Indoor Positioning Based on Bluetooth RSSI Mean Estimator for the Evacuation Supervision System Application
# indoor_tracking
