"""Trilateration algorithm for position estimation"""
import numpy as np
from typing import List, Tuple, Optional, Dict
from scipy.optimize import least_squares
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Constants for convergence detection
CONVERGENCE_THRESHOLD = 10.0  # If cost > this, solution is questionable
DEFAULT_ROOM_HEIGHT = 3.0
MIN_BEACON_DISTANCE = 2.0  # Minimum distance between beacons (meters)


class Trilateration:
    def __init__(self):
        """Initialize trilateration solver"""
        logger.info("Trilateration initialized")
    
    def validate_geometry(self, beacon_positions: List[Tuple[float, float, float]], 
                         distances: List[float]) -> Tuple[bool, str]:
        """
        Validate if beacon geometry and distances form a valid solution
        
        Returns:
            (is_valid, message) tuple
        """
        if len(beacon_positions) < 3:
            return False, "Need at least 3 beacons"
        
        # Check if beacons are reasonably spaced
        for i in range(len(beacon_positions)):
            for j in range(i + 1, len(beacon_positions)):
                b1 = beacon_positions[i]
                b2 = beacon_positions[j]
                distance = np.sqrt((b1[0]-b2[0])**2 + (b1[1]-b2[1])**2 + (b1[2]-b2[2])**2)
                if distance < MIN_BEACON_DISTANCE:
                    return False, f"Beacons {i} and {j} too close ({distance:.2f}m < {MIN_BEACON_DISTANCE}m)"
        
        # Check if distances are reasonable
        for i, d in enumerate(distances):
            if d < 0.1:
                return False, f"Distance {i} too small ({d:.2f}m)"
            if d > 50:  # Assume max range is 50m
                return False, f"Distance {i} too large ({d:.2f}m)"
        
        return True, "Geometry valid"
    
    def is_inside_beacon_triangle(self, position: Tuple[float, float], 
                                  beacon_positions: List[Tuple[float, float, float]]) -> bool:
        """
        Check if position is inside the triangle formed by beacons (2D)
        
        Returns:
            True if inside, False otherwise
        """
        if len(beacon_positions) < 3:
            return True  # Can't check
        
        x, y = position
        b1 = beacon_positions[0][:2]
        b2 = beacon_positions[1][:2]
        b3 = beacon_positions[2][:2]
        
        def sign(p1, p2, p3):
            return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
        
        d1 = sign((x, y), b1, b2)
        d2 = sign((x, y), b2, b3)
        d3 = sign((x, y), b3, b1)
        
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        
        return not (has_neg and has_pos)
    
    def estimate_2d(self, beacon_positions: List[Tuple[float, float]],
                    distances: List[float]) -> Optional[Tuple[float, float]]:
        """
        Estimate 2D position using trilateration
        
        Args:
            beacon_positions: List of (x, y) beacon positions
            distances: List of distances to each beacon
            
        Returns:
            Estimated (x, y) position or None if failed
        """
        if len(beacon_positions) < 3 or len(beacon_positions) != len(distances):
            logger.error("Invalid input: need at least 3 beacons with matching distances")
            return None
        
        def error_function(pos):
            """Calculate error for optimization"""
            x, y = pos
            errors = []
            for (bx, by), d in zip(beacon_positions, distances):
                calculated_distance = np.sqrt((x - bx)**2 + (y - by)**2)
                errors.append(calculated_distance - d)
            return errors
        
        # Initial guess (centroid of beacons)
        x0 = np.mean([pos[0] for pos in beacon_positions])
        y0 = np.mean([pos[1] for pos in beacon_positions])
        initial_guess = [x0, y0]
        
        # Solve using least squares
        try:
            result = least_squares(error_function, initial_guess, method='lm')
            
            if result.success:
                return tuple(result.x)
            else:
                logger.warning("Trilateration optimization did not converge")
                return None
                
        except Exception as e:
            logger.error(f"Error in 2D trilateration: {e}")
            return None
    
    def estimate_3d(self, beacon_positions: List[Tuple[float, float, float]], 
                    distances: List[float]) -> Optional[Tuple[float, float, float]]:
        """
        Estimate 3D position using trilateration
        
        Args:
            beacon_positions: List of (x, y, z) beacon positions
            distances: List of distances to each beacon
            
        Returns:
            Estimated (x, y, z) position or None if failed
        """
        if len(beacon_positions) < 3 or len(beacon_positions) != len(distances):
            logger.error("Invalid input: need at least 3 beacons with matching distances")
            return None
        
        def error_function(pos):
            """Calculate error for optimization"""
            x, y, z = pos
            errors = []
            for (bx, by, bz), d in zip(beacon_positions, distances):
                calculated_distance = np.sqrt((x - bx)**2 + (y - by)**2 + (z - bz)**2)
                errors.append(calculated_distance - d)
            return errors
        
        # Initial guess (centroid of beacons)
        x0 = np.mean([pos[0] for pos in beacon_positions])
        y0 = np.mean([pos[1] for pos in beacon_positions])
        z0 = np.mean([pos[2] for pos in beacon_positions])
        initial_guess = [x0, y0, z0]
        
        logger.debug(f"Trilateration input - Distances: {distances}, Beacon positions: {beacon_positions}")
        logger.debug(f"Initial guess (centroid): x={x0:.2f}, y={y0:.2f}, z={z0:.2f}")
        
        # Solve using least squares
        try:
            result = least_squares(error_function, initial_guess, method='lm')
            
            logger.debug(f"Optimization success: {result.success}, Cost: {result.cost:.4f}")
            logger.debug(f"Optimized position: x={result.x[0]:.2f}, y={result.x[1]:.2f}, z={result.x[2]:.2f}")
            
            # Check convergence quality
            if result.cost > CONVERGENCE_THRESHOLD:
                logger.warning(f"Poor convergence: Cost={result.cost:.4f} (threshold={CONVERGENCE_THRESHOLD})")
                logger.warning(f"  Position may be unreliable. Check beacon positions and distances.")
                return None
            
            if result.success:
                estimated_pos = tuple(result.x)
                
                # Validate bounds
                x, y, z = estimated_pos
                if z < 0 or z > DEFAULT_ROOM_HEIGHT + 1:
                    logger.warning(f"Position Z out of bounds: {z:.2f}m (expected 0-{DEFAULT_ROOM_HEIGHT}m)")
                
                # Check if inside beacon triangle
                if not self.is_inside_beacon_triangle((x, y), beacon_positions):
                    logger.warning(f"Position ({x:.2f}, {y:.2f}) is OUTSIDE beacon triangle")
                    logger.warning(f"  Check if measurements are correct or beacons need repositioning")
                
                return estimated_pos
            else:
                logger.warning("Trilateration optimization did not converge")
                return None
                
        except Exception as e:
            logger.error(f"Error in 3D trilateration: {e}")
            return None
    
    def calculate_accuracy(self, estimated_pos: Tuple[float, ...], 
                          beacon_positions: List[Tuple[float, ...]], 
                          distances: List[float]) -> float:
        """
        Calculate positioning accuracy (RMSE)
        
        Args:
            estimated_pos: Estimated position
            beacon_positions: Beacon positions
            distances: Measured distances
            
        Returns:
            Root mean square error
        """
        errors = []
        for beacon_pos, measured_dist in zip(beacon_positions, distances):
            # Calculate distance from estimated position to beacon
            calc_dist = np.sqrt(sum((e - b)**2 for e, b in zip(estimated_pos, beacon_pos)))
            # Error is difference between calculated and measured distance
            errors.append((calc_dist - measured_dist)**2)
        
        rmse = np.sqrt(np.mean(errors))
        return rmse
