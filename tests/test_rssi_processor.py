"""
Unit tests for RSSI Processor
"""
import pytest
import numpy as np
from src.positioning.rssi_processor import RSSIProcessor


def test_rssi_to_distance():
    """Test RSSI to distance conversion"""
    processor = RSSIProcessor(reference_rssi=-59, path_loss_exponent=2.0)
    
    # At 1 meter, RSSI should equal reference
    distance = processor.rssi_to_distance(-59)
    assert abs(distance - 1.0) < 0.01
    
    # Weaker signal means greater distance
    distance_weak = processor.rssi_to_distance(-80)
    assert distance_weak > 1.0


def test_moving_average():
    """Test moving average filter"""
    processor = RSSIProcessor()
    measurements = [-60, -62, -58, -61, -59]
    
    result = processor.apply_moving_average(measurements, window_size=5)
    expected = np.mean(measurements)
    
    assert abs(result - expected) < 0.01


def test_median_filter():
    """Test median filter"""
    processor = RSSIProcessor()
    measurements = [-60, -62, -90, -61, -59]  # -90 is outlier
    
    result = processor.apply_median_filter(measurements, window_size=5)
    assert result == -61  # Median should ignore outlier


def test_remove_outliers():
    """Test outlier removal"""
    processor = RSSIProcessor()
    measurements = [-60, -62, -100, -61, -59, -58]  # -100 is outlier
    
    filtered = processor.remove_outliers(measurements, std_threshold=2.0)
    assert -100 not in filtered
    assert len(filtered) < len(measurements)


if __name__ == "__main__":
    pytest.main([__file__])
