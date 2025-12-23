"""
Core simulation loop for DIP-IFN agent-based model.
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass, field

from .config import SimulationConfig
from .grid import Grid, CellStatus
from .interferon import InterferonField


@dataclass
class SimulationResults:
    """
    Results from a single simulation run.
    
    Attributes
    ----------
    time : np.ndarray
        Time points (hours)
    WT_total : np.ndarray
        Total WT count at each time point
    DIP_total : np.ndarray
        Total DIP count at each time point
    config : SimulationConfig
        Simulation configuration
    spatial_snapshots : Dict[int, Tuple[np.ndarray, np.ndarray]]
        Optional spatial snapshots at specific time points
    """
    time: np.ndarray
    WT_total: np.ndarray
    DIP_total: np.ndarray
    config: SimulationConfig
    spatial_snapshots: Dict[int, Tuple[np.ndarray, np.ndarray]] = field(default_factory=dict)
    
    def get_extinction_time(self, threshold: int = 0) -> float:
        """
        Get time when both WT and DIP go extinct.
        
        Parameters
        ----------
        threshold : int
            Extinction threshold (default: 0)
        
        Returns
        -------
        float
            Extinction time, or np.inf if no extinction
        """
        total = self.WT_total + self.DIP_total
        extinct_mask = total <= threshold
        
        if np.any(extinct_mask):
            return float(self.time[np.argmax(extinct_mask)])
        return np.inf
    
    def get_time_wt_greater_dip(self) -> float:
        """
        Get first time when WT > DIP.
        
        Returns
        -------
        float
            Time when WT > DIP, or 500 if never happens
        """
        wt_greater = self.WT_total > self.DIP_total
        
        if np.any(wt_greater):
            return float(self.time[np.argmax(wt_greater)])
        return 500.0


class Simulation:
    """
    Main simulation class for DIP-IFN dynamics.
    
    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration
    """
    
    def __init__(self, config: SimulationConfig):
        self.config = config
        
        # Initialize random number generator
        self.rng = np.random.default_rng(config.seed)
        
        # Initialize grid
        self.grid = Grid(
            width=config.grid_size,
            height=config.grid_size,
            max_agents=config.max_agents_per_cell,
            burst_time_mean=config.burst_time_mean,
            burst_time_std=config.burst_time_std,
            burst_time_min=config.burst_time_min,
            regeneration_time=config.regeneration_time,
            dip_wt_threshold=config.dip_wt_threshold,
            rng=self.rng,
        )
        
        # Initialize interferon field
        self.ifn = InterferonField(
            width=config.grid_size,
            height=config.grid_size,
            IFNc=config.IFNc,
            IFNst=config.IFNst,
            IFNstv=config.IFNstv,
            rng=self.rng,
        )
        
        # Results storage
        self.time_series = {
            'time': [],
            'WT_total': [],
            'DIP_total': [],
        }
        
        self.current_time = 0
    
    def initialize(self):
        """Initialize infection at grid center."""
        center_i = self.config.grid_size // 2
        center_j = self.config.grid_size // 2
        
        self.grid.initialize_infection(
            center_i=center_i,
            center_j=center_j,
            size=self.config.initial_infection_size,
            wt_count=self.config.initial_WT,
            dip_count=self.config.initial_DIP,
        )
        
        # Generate initial IFN
        infected_mask = self.grid.get_infected_cell_mask()
        self.ifn.generate_ifn(infected_mask)
        
        # Record initial state
        self._record_state()
    
    def step(self):
        """Perform one time step of the simulation."""
        # 1. Process lysis and regeneration
        self._process_lysis()
        self._process_regeneration()
        
        # 2. Enforce DIP dependency on WT
        self.grid.enforce_dip_dependency()
        
        # 3. Update infection timing
        self._update_infection_timing()
        
        # 4. Update IFN diffusion
        self.ifn.diffuse()
        
        # 5. Generate IFN for newly infected cells
        newly_infected = self.grid.get_infected_cell_mask() & (self.grid.time_since_infection == 0)
        self.ifn.generate_ifn(newly_infected)
        
        # 6. Increment time
        self.current_time += 1
        
        # 7. Record state
        self._record_state()
    
    def _process_lysis(self):
        """Process cell lysis for infected cells that have reached burst time."""
        infected_mask = self.grid.get_infected_cell_mask()
        ready_to_burst = (
            infected_mask & 
            (self.grid.time_since_infection >= self.grid.burst_time)
        )
        
        if not np.any(ready_to_burst):
            return
        
        # Get cells ready to burst
        burst_cells = np.argwhere(ready_to_burst)
        
        for i, j in burst_cells:
            wt_count = self.grid.wt_counts[i, j]
            dip_count = self.grid.dip_counts[i, j]
            
            # Calculate offspring
            wt_offspring = int(wt_count * self.config.rfWT)
            dip_offspring = int(dip_count * self.config.rfDIP)
            
            # Lyse the cell
            self.grid.wt_counts[i, j] = 0
            self.grid.dip_counts[i, j] = 0
            self.grid.status[i, j] = CellStatus.DEAD
            self.grid.time_since_death[i, j] = 0
            self.grid.time_since_infection[i, j] = 0
            
            # Distribute offspring to neighbors
            self._distribute_offspring(i, j, wt_offspring, dip_offspring)
    
    def _distribute_offspring(
        self,
        source_i: int,
        source_j: int,
        wt_offspring: int,
        dip_offspring: int,
    ):
        """
        Distribute offspring to neighboring cells.
        
        Parameters
        ----------
        source_i : int
            Source cell row
        source_j : int
            Source cell column
        wt_offspring : int
            Number of WT offspring
        dip_offspring : int
            Number of DIP offspring
        """
        if wt_offspring == 0 and dip_offspring == 0:
            return
        
        # Get neighbors
        neighbors = self.grid.neighbors(source_i, source_j)
        
        # Filter out dead/regenerating and IFN-protected cells
        valid_neighbors = []
        for ni, nj in neighbors:
            if self.grid.status[ni, nj] in (CellStatus.DEAD, CellStatus.REGENERATING):
                continue
            if self.ifn.is_protected(ni, nj):
                continue
            valid_neighbors.append((ni, nj))
        
        if len(valid_neighbors) == 0:
            # No valid neighbors, offspring die
            return
        
        # Distribute offspring randomly among valid neighbors
        for _ in range(wt_offspring):
            ni, nj = valid_neighbors[self.rng.integers(len(valid_neighbors))]
            
            # Check capacity
            if (self.grid.wt_counts[ni, nj] + self.grid.dip_counts[ni, nj]) < self.grid.max_agents:
                self.grid.wt_counts[ni, nj] += 1
                
                # Mark as infected if newly infected
                if self.grid.status[ni, nj] == CellStatus.SUSCEPTIBLE:
                    self.grid.status[ni, nj] = CellStatus.INFECTED
                    self.grid.time_since_infection[ni, nj] = 0
                    self.grid.burst_time[ni, nj] = self.grid._sample_burst_time()
        
        for _ in range(dip_offspring):
            ni, nj = valid_neighbors[self.rng.integers(len(valid_neighbors))]
            
            # Check capacity
            if (self.grid.wt_counts[ni, nj] + self.grid.dip_counts[ni, nj]) < self.grid.max_agents:
                self.grid.dip_counts[ni, nj] += 1
                
                # Mark as infected if newly infected
                if self.grid.status[ni, nj] == CellStatus.SUSCEPTIBLE:
                    self.grid.status[ni, nj] = CellStatus.INFECTED
                    self.grid.time_since_infection[ni, nj] = 0
                    self.grid.burst_time[ni, nj] = self.grid._sample_burst_time()
    
    def _process_regeneration(self):
        """Process cell regeneration for dead cells."""
        dead_mask = self.grid.status == CellStatus.DEAD
        
        # Increment time since death
        self.grid.time_since_death[dead_mask] += 1
        
        # Mark cells as regenerating
        regenerating_mask = dead_mask & (self.grid.time_since_death >= self.grid.regeneration_time)
        self.grid.status[regenerating_mask] = CellStatus.SUSCEPTIBLE
        self.grid.time_since_death[regenerating_mask] = 0
    
    def _update_infection_timing(self):
        """Update infection timing for infected cells."""
        infected_mask = self.grid.get_infected_cell_mask()
        self.grid.time_since_infection[infected_mask] += 1
    
    def _record_state(self):
        """Record current state to time series."""
        wt_total, dip_total = self.grid.get_total_agents()
        
        self.time_series['time'].append(self.current_time)
        self.time_series['WT_total'].append(wt_total)
        self.time_series['DIP_total'].append(dip_total)
    
    def run(self, save_snapshots: List[int] = None) -> SimulationResults:
        """
        Run the full simulation.
        
        Parameters
        ----------
        save_snapshots : List[int], optional
            Time points at which to save spatial snapshots
        
        Returns
        -------
        SimulationResults
            Simulation results
        """
        # Initialize
        self.initialize()
        
        # Prepare snapshots
        snapshots = {}
        if save_snapshots is None:
            save_snapshots = []
        
        # Run simulation
        for t in range(1, self.config.T + 1):
            self.step()
            
            # Save snapshot if requested
            if t in save_snapshots:
                snapshots[t] = (
                    self.grid.wt_counts.copy(),
                    self.grid.dip_counts.copy(),
                )
        
        # Convert time series to arrays
        results = SimulationResults(
            time=np.array(self.time_series['time']),
            WT_total=np.array(self.time_series['WT_total']),
            DIP_total=np.array(self.time_series['DIP_total']),
            config=self.config,
            spatial_snapshots=snapshots,
        )
        
        return results


def run_simulation(
    config: SimulationConfig,
    save_snapshots: List[int] = None,
) -> SimulationResults:
    """
    Run a single simulation.
    
    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration
    save_snapshots : List[int], optional
        Time points at which to save spatial snapshots
    
    Returns
    -------
    SimulationResults
        Simulation results
    """
    sim = Simulation(config)
    return sim.run(save_snapshots=save_snapshots)


def run_replicates(
    config: SimulationConfig,
    n_reps: int = None,
    save_snapshots: List[int] = None,
) -> List[SimulationResults]:
    """
    Run multiple replicate simulations.
    
    Parameters
    ----------
    config : SimulationConfig
        Base simulation configuration
    n_reps : int, optional
        Number of replicates (defaults to config.n_reps)
    save_snapshots : List[int], optional
        Time points at which to save spatial snapshots
    
    Returns
    -------
    List[SimulationResults]
        List of results from each replicate
    """
    if n_reps is None:
        n_reps = config.n_reps
    
    results = []
    
    for rep in range(n_reps):
        # Create config with unique seed
        rep_config = SimulationConfig(
            **{**config.to_dict(), 'seed': config.seed + rep if config.seed is not None else None}
        )
        
        result = run_simulation(rep_config, save_snapshots=save_snapshots)
        results.append(result)
    
    return results

