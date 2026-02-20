"""
Configuration management
"""
import json
from pathlib import Path
from typing import Any


class Config:
    def __init__(self, config_file: str = "config/settings.json"):
        """
        Initialize configuration
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = Path(config_file)
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Default configuration
        self.defaults = {
            'scan_interval': 2.0,  # seconds
            'scan_duration': 5.0,  # seconds
            'rssi_reference': -47,  # dBm at 1 meter (measured)
            'path_loss_exponent': 3.0,  # Environmental factor (indoor, with walls)
            'filter_window_size': 5,
            'min_beacons_required': 3,
            'log_level': 'INFO',
            'data_directory': 'data/logs'
        }
        
        # Load or create config
        if self.config_file.exists():
            self.load()
        else:
            self.config = self.defaults.copy()
            self.save()
    
    def load(self):
        """Load configuration from file"""
        try:
            with open(self.config_file, 'r') as f:
                loaded_config = json.load(f)
            
            # Merge with defaults
            self.config = self.defaults.copy()
            self.config.update(loaded_config)
            
        except Exception as e:
            print(f"Error loading config, using defaults: {e}")
            self.config = self.defaults.copy()
    
    def save(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.config[key] = value
        self.save()
    
    def __getattr__(self, key: str) -> Any:
        """Allow accessing config values as attributes"""
        if key in ['config', 'config_file', 'defaults']:
            return object.__getattribute__(self, key)
        return self.config.get(key)
