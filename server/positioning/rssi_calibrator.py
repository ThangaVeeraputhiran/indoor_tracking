"""
RSSI Calibration Tool
Measures RSSI at known distances to calibrate path loss model
"""
import statistics
from typing import Dict, List, Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)


class RSSICalibrator:
    """Calibrate RSSI-to-distance conversion using measurements at known distances"""
    
    def __init__(self):
        self.measurements: Dict[float, List[int]] = {}  # distance -> [RSSI values]
        
    def add_measurement(self, distance: float, rssi: int) -> None:
        """Record RSSI measurement at known distance"""
        if distance not in self.measurements:
            self.measurements[distance] = []
        self.measurements[distance].append(rssi)
        logger.info(f"Recorded RSSI={rssi} dBm at distance={distance}m")
    
    def get_statistics(self) -> Dict[float, Dict]:
        """Get mean/median RSSI for each distance"""
        stats = {}
        for distance in sorted(self.measurements.keys()):
            values = self.measurements[distance]
            stats[distance] = {
                'count': len(values),
                'mean': statistics.mean(values),
                'median': statistics.median(values),
                'stdev': statistics.stdev(values) if len(values) > 1 else 0,
                'min': min(values),
                'max': max(values)
            }
        return stats
    
    def calculate_path_loss_exponent(self) -> Tuple[float, float]:
        """
        Calculate path loss exponent from measurements
        Using log-distance model: distance = 10^((ref_rssi - rssi) / (10*n))
        
        Returns:
            (reference_rssi, path_loss_exponent) tuple
        """
        if len(self.measurements) < 2:
            logger.error("Need at least 2 distance points for calibration")
            return None, None
        
        stats = self.get_statistics()
        distances = sorted(stats.keys())
        
        # Use two reference points for linear regression
        d1, d2 = distances[0], distances[-1]
        rssi1 = stats[d1]['median']
        rssi2 = stats[d2]['median']
        
        # From log-distance model:
        # n = (rssi1 - rssi2) / (10 * log10(d2/d1))
        import math
        n = (rssi1 - rssi2) / (10 * math.log10(d2 / d1))
        
        # reference_rssi is the RSSI at 1 meter
        # Using first measurement as reference
        ref_rssi = rssi1 + 10 * n * math.log10(d1)
        
        logger.info(f"Calibration Results:")
        logger.info(f"  Reference RSSI (at 1m): {ref_rssi:.1f} dBm")
        logger.info(f"  Path Loss Exponent: {n:.2f}")
        logger.info(f"  (Typical range: 2.0-3.5)")
        
        return ref_rssi, n
    
    def validate_model(self, reference_rssi: float, path_loss_exponent: float) -> Dict:
        """
        Validate calibrated model against measurements
        
        Returns:
            Dictionary with error metrics
        """
        from .rssi_processor import RSSIProcessor
        processor = RSSIProcessor(reference_rssi, path_loss_exponent)
        
        stats = self.get_statistics()
        errors = []
        
        for distance in sorted(stats.keys()):
            rssi = stats[distance]['median']
            calculated_distance = processor.rssi_to_distance(rssi)
            error = abs(calculated_distance - distance)
            error_percent = (error / distance) * 100 if distance > 0 else 0
            
            logger.info(f"  {distance}m: Measured RSSI={rssi:.1f} → Calculated={calculated_distance:.2f}m (error={error:.2f}m, {error_percent:.1f}%)")
            errors.append(error)
        
        import statistics as stats_module
        mean_error = statistics.mean(errors)
        max_error = max(errors)
        
        result = {
            'mean_error_m': mean_error,
            'max_error_m': max_error,
            'reference_rssi': reference_rssi,
            'path_loss_exponent': path_loss_exponent
        }
        
        logger.info(f"Validation: Mean Error={mean_error:.2f}m, Max Error={max_error:.2f}m")
        return result
    
    def clear(self) -> None:
        """Clear all measurements"""
        self.measurements = {}
        logger.info("Calibration data cleared")
