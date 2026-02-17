"""
Mean Estimator for Position Calculation
Based on RSSI mean values from multiple beacons
"""
import numpy as np
from typing import Dict, Optional, Tuple
from .rssi_processor import RSSIProcessor
from .trilateration import Trilateration
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MeanEstimator:
    def __init__(
        self,
        beacon_positions: Optional[Dict[str, Tuple[float, float, float]]] = None,
        rssi_reference: float = -59,
        path_loss_exponent: float = 2.0,
        filter_window_size: int = 10,
    ):
        """
        Initialize Mean Estimator
        
        Args:
            beacon_positions: Dictionary mapping beacon address to (x, y, z) positions
        """
        self.rssi_processor = RSSIProcessor(
            reference_rssi=rssi_reference,
            path_loss_exponent=path_loss_exponent,
        )
        self.trilateration = Trilateration()
        self.beacon_positions = beacon_positions or {}
        self.filter_window_size = max(3, int(filter_window_size))
        self.rssi_history: Dict[str, list] = {}
        logger.info("MeanEstimator initialized")
    
    def set_beacon_positions(self, beacon_positions: Dict[str, Tuple[float, float, float]]):
        """
        Set or update beacon positions
        
        Args:
            beacon_positions: Dictionary mapping beacon address to (x, y, z) positions
        """
        self.beacon_positions = beacon_positions
        logger.info(f"Updated beacon positions: {len(beacon_positions)} beacons")
    
    def estimate_position(self, rssi_data: Dict[str, float]) -> Optional[Dict[str, float]]:
        """
        Estimate position using mean RSSI values and trilateration
        
        Args:
            rssi_data: Dictionary mapping beacon address to RSSI value
            
        Returns:
            Estimated position as {'x': x, 'y': y, 'z': z} or None if insufficient data
        """
        if len(rssi_data) < 3:
            logger.warning(f"Insufficient beacons for positioning: {len(rssi_data)} (need at least 3)")
            return None
        
        # Convert RSSI to distances
        distances = {}
        positions = []
        distance_list = []
        
        for beacon_addr, rssi in rssi_data.items():
            if beacon_addr not in self.beacon_positions:
                logger.warning(f"Unknown beacon: {beacon_addr}")
                continue

            # Use raw RSSI without filtering for now (to test responsiveness)
            filtered_rssi = rssi
            
            # Calculate distance from RSSI
            distance = self.rssi_processor.rssi_to_distance(filtered_rssi)
            distances[beacon_addr] = distance
            
            # Prepare data for trilateration
            beacon_pos = self.beacon_positions[beacon_addr]
            positions.append(beacon_pos)
            distance_list.append(distance)
            
            logger.debug(f"Beacon {beacon_addr}: RSSI={rssi:.1f}dBm, Distance={distance:.2f}m")
        
        if len(positions) < 3:
            logger.warning("Not enough known beacons for trilateration")
            return None
        
        # Perform trilateration
        try:
            estimated_pos = self.trilateration.estimate_3d(positions, distance_list)
            
            if estimated_pos is not None:
                result = {
                    'x': estimated_pos[0],
                    'y': estimated_pos[1],
                    'z': estimated_pos[2]
                }
                logger.info(f"Position estimated: x={result['x']:.2f}, y={result['y']:.2f}, z={result['z']:.2f}")
                return result
            else:
                logger.error("Trilateration failed")
                return None
                
        except Exception as e:
            logger.error(f"Error in position estimation: {e}")
            return None
    
    def estimate_position_2d(self, rssi_data: Dict[str, float]) -> Optional[Dict[str, float]]:
        """
        Estimate 2D position (x, y only)
        
        Args:
            rssi_data: Dictionary mapping beacon address to RSSI value
            
        Returns:
            Estimated position as {'x': x, 'y': y} or None if insufficient data
        """
        position_3d = self.estimate_position(rssi_data)
        
        if position_3d is None:
            return None
        
        return {'x': position_3d['x'], 'y': position_3d['y']}
