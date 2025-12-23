"""
Configuration classes for DIP-IFN simulations.
"""

from dataclasses import dataclass, field
from typing import Optional, Tuple
import numpy as np


@dataclass
class SimulationConfig:
    """
    Configuration for a single DIP-IFN simulation.
    
    Parameters
    ----------
    grid_size : int
        Size of the square lattice (default: 1000x1000)
    rfWT : float
        Reproduction fitness for wild-type virus (agents produced per agent per lysis)
    rfDIP : float
        Reproduction fitness for defective interfering particles
    IFNst : float
        Interferon strength (0=none, 1=very strong, 250=medium, 500=weak)
    IFNstv : float
        IFN strength scaling value (default: 50)
    IFNc : float
        Initial IFN concentration when cell is infected (default: 100)
    initial_WT : int
        Number of WT viruses per cell in initial infected region
    initial_DIP : int
        Number of DIPs per cell in initial infected region
    T : int
        Total simulation time in hours (default: 360 = 15 days)
    n_reps : int
        Number of stochastic replicates (default: 10)
    max_agents_per_cell : int
        Maximum agents allowed per cell (default: 500)
    burst_time_mean : float
        Mean burst time in hours (default: 9)
    burst_time_std : float
        Standard deviation of burst time in hours (default: 2)
    burst_time_min : float
        Minimum burst time in hours (default: 2)
    regeneration_time : float
        Cell regeneration time after lysis in hours (default: 24)
    dip_wt_threshold : int
        Minimum WT count required for DIP survival (default: 5)
    seed : Optional[int]
        Random seed for reproducibility
    """
    
    # Grid parameters
    grid_size: int = 1000
    
    # Reproduction fitness
    rfWT: float = 16.0
    rfDIP: float = 20.0
    
    # Interferon parameters
    IFNst: float = 0.0  # 0, 1, 250, or 500
    IFNstv: float = 50.0
    IFNc: float = 100.0
    
    # Initial conditions
    initial_WT: int = 10
    initial_DIP: int = 100
    initial_infection_size: int = 3  # 3x3 block
    
    # Time parameters
    T: int = 360  # 15 days at 1 hour per step
    n_reps: int = 10
    
    # Cell parameters
    max_agents_per_cell: int = 500
    burst_time_mean: float = 9.0
    burst_time_std: float = 2.0
    burst_time_min: float = 2.0
    regeneration_time: float = 24.0
    dip_wt_threshold: int = 5
    
    # Random seed
    seed: Optional[int] = None
    
    def __post_init__(self):
        """Validate configuration parameters."""
        if self.grid_size <= 0:
            raise ValueError("grid_size must be positive")
        if self.rfWT < 0 or self.rfDIP < 0:
            raise ValueError("Reproduction fitness must be non-negative")
        if self.IFNst < 0:
            raise ValueError("IFN strength must be non-negative")
        if self.initial_WT < 0 or self.initial_DIP < 0:
            raise ValueError("Initial conditions must be non-negative")
        if self.T <= 0:
            raise ValueError("Simulation time must be positive")
        if self.n_reps <= 0:
            raise ValueError("Number of replicates must be positive")
    
    def get_initial_wt_dip_ratio(self) -> float:
        """Calculate initial WT/DIP ratio."""
        if self.initial_DIP == 0:
            return float('inf') if self.initial_WT > 0 else 0.0
        return self.initial_WT / self.initial_DIP
    
    def to_dict(self):
        """Convert config to dictionary."""
        return {
            'grid_size': self.grid_size,
            'rfWT': self.rfWT,
            'rfDIP': self.rfDIP,
            'IFNst': self.IFNst,
            'IFNstv': self.IFNstv,
            'IFNc': self.IFNc,
            'initial_WT': self.initial_WT,
            'initial_DIP': self.initial_DIP,
            'T': self.T,
            'n_reps': self.n_reps,
            'seed': self.seed,
        }
    
    @classmethod
    def from_dict(cls, d):
        """Create config from dictionary."""
        return cls(**d)


@dataclass
class ParameterSweepConfig:
    """
    Configuration for parameter sweep experiments.
    
    Parameters
    ----------
    rfWT_values : list
        List of WT reproduction fitness values to sweep
    rfDIP_values : list
        List of DIP reproduction fitness values to sweep
    IFNst_values : list
        List of IFN strength values to sweep
    initial_conditions : list of tuples
        List of (initial_WT, initial_DIP) pairs
    base_config : SimulationConfig
        Base configuration with other parameters
    n_jobs : int
        Number of parallel jobs (default: 1)
    """
    
    rfWT_values: list = field(default_factory=lambda: [4, 8, 12, 16, 20, 24, 28, 32, 36, 40])
    rfDIP_values: list = field(default_factory=lambda: [4, 8, 12, 16, 20, 24, 28, 32, 36, 40])
    IFNst_values: list = field(default_factory=lambda: [0, 1, 250, 500])
    initial_conditions: list = field(default_factory=lambda: [(1, 100), (10, 100), (100, 100)])
    base_config: SimulationConfig = field(default_factory=SimulationConfig)
    n_jobs: int = 1
    
    def generate_configs(self):
        """
        Generate all parameter combinations.
        
        Yields
        ------
        SimulationConfig
            Individual simulation configurations for each parameter combination
        """
        import itertools
        
        for rfWT, rfDIP, IFNst, (init_WT, init_DIP) in itertools.product(
            self.rfWT_values,
            self.rfDIP_values,
            self.IFNst_values,
            self.initial_conditions
        ):
            config = SimulationConfig(
                grid_size=self.base_config.grid_size,
                rfWT=rfWT,
                rfDIP=rfDIP,
                IFNst=IFNst,
                IFNstv=self.base_config.IFNstv,
                IFNc=self.base_config.IFNc,
                initial_WT=init_WT,
                initial_DIP=init_DIP,
                T=self.base_config.T,
                n_reps=self.base_config.n_reps,
                seed=self.base_config.seed,
            )
            yield config
    
    def count_total_simulations(self):
        """Count total number of simulations in sweep."""
        return (len(self.rfWT_values) * 
                len(self.rfDIP_values) * 
                len(self.IFNst_values) * 
                len(self.initial_conditions) * 
                self.base_config.n_reps)

