"""
Data Collector for storing position and RSSI data
"""
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class DataCollector:
    def __init__(self, data_dir: str = "data/logs"):
        """
        Initialize data collector
        
        Args:
            data_dir: Directory for storing data files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Create CSV file for position data
        self.position_file = self.data_dir / f"positions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self._init_position_file()
        
        logger.info(f"DataCollector initialized: {self.data_dir}")
    
    def _init_position_file(self):
        """Initialize position data CSV file with headers"""
        with open(self.position_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'scanner_id', 'x', 'y', 'z'])
        logger.info(f"Position file created: {self.position_file}")
    
    def store_position(self, position: Optional[Dict[str, float]], scanner_id: str = 'SCANNER_1'):
        """
        Store position data to CSV file
        
        Args:
            position: Dictionary with x, y, z coordinates
            scanner_id: Identifier for the scanner that generated this position
        """
        if position is None:
            return
        
        timestamp = datetime.now().isoformat()
        
        try:
            with open(self.position_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    timestamp,
                    scanner_id,
                    position.get('x', 0.0),
                    position.get('y', 0.0),
                    position.get('z', 0.0)
                ])
            logger.debug(f"Position stored [{scanner_id}]: {position}")
            
        except Exception as e:
            logger.error(f"Error storing position: {e}")
    
    def store_rssi_data(self, rssi_data: Dict[str, float], scanner_id: str = 'SCANNER_1', filename: Optional[str] = None):
        """
        Store RSSI data to JSON file
        
        Args:
            rssi_data: Dictionary mapping beacon address to RSSI
            scanner_id: Identifier for the scanner that generated this RSSI data
            filename: Optional custom filename
        """
        if filename is None:
            filename = f"rssi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.data_dir / filename
        
        data_entry = {
            'timestamp': datetime.now().isoformat(),
            'scanner_id': scanner_id,
            'rssi_data': rssi_data
        }
        
        try:
            # Append to existing file or create new
            if filepath.exists():
                with open(filepath, 'r') as f:
                    existing_data = json.load(f)
                existing_data.append(data_entry)
            else:
                existing_data = [data_entry]
            
            with open(filepath, 'w') as f:
                json.dump(existing_data, f, indent=2)
            
            logger.debug(f"RSSI data stored: {filepath}")
            
        except Exception as e:
            logger.error(f"Error storing RSSI data: {e}")
    
    def export_to_csv(self, data: list, filename: str, headers: list):
        """
        Export data to CSV file
        
        Args:
            data: List of data rows
            filename: Output filename
            headers: Column headers
        """
        filepath = self.data_dir / filename
        
        try:
            with open(filepath, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(data)
            
            logger.info(f"Data exported to CSV: {filepath}")
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
