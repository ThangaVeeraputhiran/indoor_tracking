"""
Storage module for beacon configurations and historical data
"""
import json
from pathlib import Path
from typing import Dict, List, Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)


class BeaconStorage:
    def __init__(self, config_file: str = "config/beacons.json"):
        """
        Initialize beacon storage
        
        Args:
            config_file: Path to beacon configuration file
        """
        self.config_file = Path(config_file)
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        logger.info(f"BeaconStorage initialized: {self.config_file}")
    
    def load_beacons(self) -> Dict[str, Tuple[float, float, float]]:
        """
        Load beacon positions from configuration file
        
        Returns:
            Dictionary mapping beacon address to (x, y, z) position
        """
        if not self.config_file.exists():
            logger.warning(f"Beacon config file not found: {self.config_file}")
            return {}
        
        try:
            with open(self.config_file, 'r') as f:
                data = json.load(f)
            
            beacons = {}
            for beacon in data.get('beacons', []):
                address = beacon['address']
                position = (
                    beacon['position']['x'],
                    beacon['position']['y'],
                    beacon['position']['z']
                )
                beacons[address] = position
            
            logger.info(f"Loaded {len(beacons)} beacons from config")
            return beacons
            
        except Exception as e:
            logger.error(f"Error loading beacon config: {e}")
            return {}
    
    def save_beacons(self, beacons: Dict[str, Dict]):
        """
        Save beacon configurations to file
        
        Args:
            beacons: Dictionary with beacon data
        """
        beacon_list = []
        
        for address, data in beacons.items():
            beacon_entry = {
                'address': address,
                'name': data.get('name', 'Unknown'),
                'position': {
                    'x': data['position'][0],
                    'y': data['position'][1],
                    'z': data['position'][2]
                }
            }
            beacon_list.append(beacon_entry)
        
        config_data = {
            'beacons': beacon_list
        }
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            logger.info(f"Saved {len(beacons)} beacons to config")
            
        except Exception as e:
            logger.error(f"Error saving beacon config: {e}")
    
    def add_beacon(self, address: str, name: str, x: float, y: float, z: float = 0.0):
        """
        Add or update a beacon in the configuration
        
        Args:
            address: Beacon MAC address
            name: Beacon name
            x, y, z: Beacon position coordinates
        """
        beacons = self.load_beacons()
        
        beacons[address] = {
            'name': name,
            'position': (x, y, z)
        }
        
        self.save_beacons(beacons)
        logger.info(f"Added beacon: {address} at ({x}, {y}, {z})")
