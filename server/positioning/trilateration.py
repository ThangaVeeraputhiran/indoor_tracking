"""
Trilateration algorithm for position estimation
"""
import numpy as np
from typing import List, Tuple, Optional
from scipy.optimize import least_squares
from utils.logger import setup_logger

logger = setup_logger(__name__)


class Trilateration:
    def __init__(self):
        """Initialize trilateration solver"""
        logger.info("Trilateration initialized")
    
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
            
            if result.success:
                return tuple(result.x)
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
