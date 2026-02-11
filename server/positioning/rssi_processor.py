"""
RSSI Signal Processing and Filtering
"""
import numpy as np
from typing import List
from utils.logger import setup_logger

logger = setup_logger(__name__)


class RSSIProcessor:
    def __init__(self, reference_rssi: float = -59, path_loss_exponent: float = 2.0):
        """
        Initialize RSSI processor
        
        Args:
            reference_rssi: RSSI at 1 meter distance (dBm)
            path_loss_exponent: Environmental path loss exponent (2.0-4.0)
        """
        self.reference_rssi = reference_rssi
        self.path_loss_exponent = path_loss_exponent
        logger.info(f"RSSIProcessor initialized: ref_rssi={reference_rssi}, n={path_loss_exponent}")
    
    def rssi_to_distance(self, rssi: float) -> float:
        """
        Convert RSSI to distance using log-distance path loss model
        
        Formula: d = 10^((RSSI_ref - RSSI) / (10 * n))
        
        Args:
            rssi: Measured RSSI value (dBm)
            
        Returns:
            Estimated distance in meters
        """
        if rssi >= 0:
            logger.warning(f"Invalid RSSI value: {rssi}")
            return 0.0
        
        distance = 10 ** ((self.reference_rssi - rssi) / (10 * self.path_loss_exponent))
        return distance
    
    def apply_kalman_filter(self, measurements: List[float], 
                           process_variance: float = 1e-5,
                           measurement_variance: float = 0.1) -> float:
        """
        Apply Kalman filter to RSSI measurements
        
        Args:
            measurements: List of RSSI measurements
            process_variance: Process noise variance
            measurement_variance: Measurement noise variance
            
        Returns:
            Filtered RSSI estimate
        """
        if not measurements:
            return 0.0
        
        # Initialize
        estimate = measurements[0]
        error_estimate = 1.0
        
        # Kalman filter iterations
        for measurement in measurements[1:]:
            # Prediction
            error_prediction = error_estimate + process_variance
            
            # Update
            kalman_gain = error_prediction / (error_prediction + measurement_variance)
            estimate = estimate + kalman_gain * (measurement - estimate)
            error_estimate = (1 - kalman_gain) * error_prediction
        
        return estimate
    
    def apply_moving_average(self, measurements: List[float], window_size: int = 5) -> float:
        """
        Apply moving average filter
        
        Args:
            measurements: List of RSSI measurements
            window_size: Size of moving average window
            
        Returns:
            Filtered RSSI value
        """
        if not measurements:
            return 0.0
        
        window = measurements[-window_size:]
        return np.mean(window)
    
    def apply_median_filter(self, measurements: List[float], window_size: int = 5) -> float:
        """
        Apply median filter to reduce outliers
        
        Args:
            measurements: List of RSSI measurements
            window_size: Size of median filter window
            
        Returns:
            Filtered RSSI value
        """
        if not measurements:
            return 0.0
        
        window = measurements[-window_size:]
        return np.median(window)
    
    def remove_outliers(self, measurements: List[float], std_threshold: float = 2.0) -> List[float]:
        """
        Remove outliers using standard deviation threshold
        
        Args:
            measurements: List of RSSI measurements
            std_threshold: Standard deviation threshold
            
        Returns:
            Filtered list without outliers
        """
        if len(measurements) < 3:
            return measurements
        
        measurements_array = np.array(measurements)
        mean = np.mean(measurements_array)
        std = np.std(measurements_array)
        
        filtered = measurements_array[np.abs(measurements_array - mean) <= std_threshold * std]
        return filtered.tolist()
