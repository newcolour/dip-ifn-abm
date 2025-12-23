"""
Grid and cell management for the 2D lattice.
"""

import numpy as np
from enum import IntEnum
from typing import Tuple, List


class CellStatus(IntEnum):
    """Cell infection status."""
    SUSCEPTIBLE = 0
    INFECTED = 1
    DEAD = 2
    REGENERATING = 3


class Grid:
    """
    2D lattice for agent-based model with periodic boundary conditions.
    
    Parameters
    ----------
    width : int
        Grid width
    height : int
        Grid height
    max_agents : int
        Maximum agents per cell
    burst_time_mean : float
        Mean burst time in hours
    burst_time_std : float
        Standard deviation of burst time
    burst_time_min : float
        Minimum burst time
    regeneration_time : float
        Cell regeneration time after lysis
    dip_wt_threshold : int
        Minimum WT required for DIP survival
    rng : np.random.Generator
        Random number generator
    """
    
    def __init__(
        self,
        width: int,
        height: int,
        max_agents: int = 500,
        burst_time_mean: float = 9.0,
        burst_time_std: float = 2.0,
        burst_time_min: float = 2.0,
        regeneration_time: float = 24.0,
        dip_wt_threshold: int = 5,
        rng: np.random.Generator = None,
    ):
        self.width = width
        self.height = height
        self.max_agents = max_agents
        self.burst_time_mean = burst_time_mean
        self.burst_time_std = burst_time_std
        self.burst_time_min = burst_time_min
        self.regeneration_time = regeneration_time
        self.dip_wt_threshold = dip_wt_threshold
        self.rng = rng if rng is not None else np.random.default_rng()
        
        # Agent counts
        self.wt_counts = np.zeros((height, width), dtype=np.int32)
        self.dip_counts = np.zeros((height, width), dtype=np.int32)
        
        # Cell status
        self.status = np.full((height, width), CellStatus.SUSCEPTIBLE, dtype=np.int8)
        
        # Timing arrays
        self.time_since_infection = np.zeros((height, width), dtype=np.float32)
        self.burst_time = np.zeros((height, width), dtype=np.float32)
        self.time_since_death = np.zeros((height, width), dtype=np.float32)
    
    def neighbors(self, i: int, j: int) -> List[Tuple[int, int]]:
        """
        Get 8-neighbor coordinates with periodic boundary conditions.
        
        Parameters
        ----------
        i : int
            Row index
        j : int
            Column index
        
        Returns
        -------
        List[Tuple[int, int]]
            List of (row, col) neighbor coordinates
        """
        neighbors = []
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                # Periodic boundary conditions
                ni = (i + di) % self.height
                nj = (j + dj) % self.width
                neighbors.append((ni, nj))
        return neighbors
    
    def get_all_neighbors(self) -> np.ndarray:
        """
        Precompute neighbor indices for all cells.
        
        Returns
        -------
        np.ndarray
            Array of shape (height, width, 8, 2) with neighbor coordinates
        """
        neighbors = np.zeros((self.height, self.width, 8, 2), dtype=np.int32)
        
        for i in range(self.height):
            for j in range(self.width):
                neigh_list = self.neighbors(i, j)
                for k, (ni, nj) in enumerate(neigh_list):
                    neighbors[i, j, k, 0] = ni
                    neighbors[i, j, k, 1] = nj
        
        return neighbors
    
    def initialize_infection(
        self,
        center_i: int,
        center_j: int,
        size: int,
        wt_count: int,
        dip_count: int,
    ):
        """
        Initialize infection in a square region.
        
        Parameters
        ----------
        center_i : int
            Center row
        center_j : int
            Center column
        size : int
            Size of infection region (size x size)
        wt_count : int
            Initial WT count per cell
        dip_count : int
            Initial DIP count per cell
        """
        half_size = size // 2
        
        for di in range(-half_size, half_size + 1):
            for dj in range(-half_size, half_size + 1):
                i = (center_i + di) % self.height
                j = (center_j + dj) % self.width
                
                self.wt_counts[i, j] = wt_count
                self.dip_counts[i, j] = dip_count
                self.status[i, j] = CellStatus.INFECTED
                self.time_since_infection[i, j] = 0.0
                self.burst_time[i, j] = self._sample_burst_time()
    
    def _sample_burst_time(self) -> float:
        """
        Sample burst time from clipped Gaussian distribution.
        
        Returns
        -------
        float
            Burst time in hours
        """
        burst = self.rng.normal(self.burst_time_mean, self.burst_time_std)
        return max(burst, self.burst_time_min)
    
    def enforce_dip_dependency(self):
        """
        Kill DIPs in cells with insufficient WT.
        
        DIPs require at least dip_wt_threshold WT to survive.
        """
        mask = self.wt_counts < self.dip_wt_threshold
        self.dip_counts[mask] = 0
    
    def get_total_agents(self) -> Tuple[int, int]:
        """
        Get total WT and DIP counts across grid.
        
        Returns
        -------
        Tuple[int, int]
            (total_WT, total_DIP)
        """
        return int(np.sum(self.wt_counts)), int(np.sum(self.dip_counts))
    
    def get_infected_cell_mask(self) -> np.ndarray:
        """
        Get boolean mask of infected cells.
        
        Returns
        -------
        np.ndarray
            Boolean array of shape (height, width)
        """
        return self.status == CellStatus.INFECTED
    
    def get_susceptible_cell_mask(self) -> np.ndarray:
        """
        Get boolean mask of susceptible cells.
        
        Returns
        -------
        np.ndarray
            Boolean array of shape (height, width)
        """
        return self.status == CellStatus.SUSCEPTIBLE
    
    def get_dead_cell_mask(self) -> np.ndarray:
        """
        Get boolean mask of dead/regenerating cells.
        
        Returns
        -------
        np.ndarray
            Boolean array of shape (height, width)
        """
        return (self.status == CellStatus.DEAD) | (self.status == CellStatus.REGENERATING)
    
    def copy(self):
        """
        Create a deep copy of the grid.
        
        Returns
        -------
        Grid
            Copy of the grid
        """
        new_grid = Grid(
            self.width,
            self.height,
            self.max_agents,
            self.burst_time_mean,
            self.burst_time_std,
            self.burst_time_min,
            self.regeneration_time,
            self.dip_wt_threshold,
            self.rng,
        )
        
        new_grid.wt_counts = self.wt_counts.copy()
        new_grid.dip_counts = self.dip_counts.copy()
        new_grid.status = self.status.copy()
        new_grid.time_since_infection = self.time_since_infection.copy()
        new_grid.burst_time = self.burst_time.copy()
        new_grid.time_since_death = self.time_since_death.copy()
        
        return new_grid

