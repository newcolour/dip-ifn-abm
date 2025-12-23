"""
Experiment orchestration and parameter sweep utilities.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import itertools

from .config import SimulationConfig, ParameterSweepConfig
from .simulation import run_simulation, run_replicates, SimulationResults


def run_parameter_sweep(
    sweep_config: ParameterSweepConfig,
    save_snapshots: List[int] = None,
    show_progress: bool = True,
) -> Dict[Tuple, List[SimulationResults]]:
    """
    Run a full parameter sweep.
    
    Parameters
    ----------
    sweep_config : ParameterSweepConfig
        Parameter sweep configuration
    save_snapshots : List[int], optional
        Time points at which to save spatial snapshots
    show_progress : bool
        Whether to show progress bar
    
    Returns
    -------
    Dict[Tuple, List[SimulationResults]]
        Dictionary mapping parameter tuples to list of replicate results
    """
    # Generate all configurations
    configs = list(sweep_config.generate_configs())
    total_configs = len(configs)
    
    print(f"Running parameter sweep: {total_configs} configurations")
    print(f"Total simulations: {sweep_config.count_total_simulations()}")
    
    results_dict = {}
    
    if sweep_config.n_jobs == 1:
        # Sequential execution
        if show_progress:
            configs_iter = tqdm(configs, desc="Parameter sweep")
        else:
            configs_iter = configs
        
        for config in configs_iter:
            key = _make_key(config)
            results = run_replicates(config, save_snapshots=save_snapshots)
            results_dict[key] = results
    
    else:
        # Parallel execution
        with ProcessPoolExecutor(max_workers=sweep_config.n_jobs) as executor:
            # Submit all jobs
            future_to_config = {
                executor.submit(_run_config_wrapper, config, save_snapshots): config
                for config in configs
            }
            
            # Collect results
            if show_progress:
                futures_iter = tqdm(
                    as_completed(future_to_config),
                    total=len(future_to_config),
                    desc="Parameter sweep"
                )
            else:
                futures_iter = as_completed(future_to_config)
            
            for future in futures_iter:
                config = future_to_config[future]
                try:
                    results = future.result()
                    key = _make_key(config)
                    results_dict[key] = results
                except Exception as exc:
                    print(f"Configuration {_make_key(config)} generated exception: {exc}")
    
    return results_dict


def _run_config_wrapper(config: SimulationConfig, save_snapshots: List[int] = None):
    """Wrapper for parallel execution."""
    return run_replicates(config, save_snapshots=save_snapshots)


def _make_key(config: SimulationConfig) -> Tuple:
    """Create a hashable key from simulation configuration."""
    return (
        config.rfWT,
        config.rfDIP,
        config.IFNst,
        config.initial_WT,
        config.initial_DIP,
    )


def organize_results_by_condition(
    results_dict: Dict[Tuple, List[SimulationResults]],
) -> Dict[str, Dict]:
    """
    Organize results by experimental conditions.
    
    Parameters
    ----------
    results_dict : Dict[Tuple, List[SimulationResults]]
        Raw results dictionary
    
    Returns
    -------
    Dict[str, Dict]
        Organized results with nested structure:
        {
            'IFNst_0': {
                'initial_ratio_0.01': {(rfWT, rfDIP): [results]},
                'initial_ratio_0.1': {...},
                'initial_ratio_1': {...},
            },
            'IFNst_1': {...},
            ...
        }
    """
    organized = {}
    
    for key, results in results_dict.items():
        rfWT, rfDIP, IFNst, init_WT, init_DIP = key
        
        # Compute initial ratio
        if init_DIP > 0:
            ratio = init_WT / init_DIP
        else:
            ratio = float('inf')
        
        # Create nested structure
        ifn_key = f'IFNst_{IFNst}'
        if ratio == 0.01:
            ratio_key = 'initial_ratio_0.01'
        elif ratio == 0.1:
            ratio_key = 'initial_ratio_0.1'
        elif ratio == 1.0:
            ratio_key = 'initial_ratio_1'
        else:
            ratio_key = f'initial_ratio_{ratio}'
        
        if ifn_key not in organized:
            organized[ifn_key] = {}
        if ratio_key not in organized[ifn_key]:
            organized[ifn_key][ratio_key] = {}
        
        organized[ifn_key][ratio_key][(rfWT, rfDIP)] = results
    
    return organized


def run_wt_only_controls(
    rfWT_values: List[float],
    IFNst_values: List[float],
    initial_WT: int,
    base_config: SimulationConfig,
    n_jobs: int = 1,
    show_progress: bool = True,
) -> Dict[Tuple[float, float], List[SimulationResults]]:
    """
    Run WT-only control simulations (no DIPs) for NWTNorm calculations.
    
    Parameters
    ----------
    rfWT_values : List[float]
        WT reproduction fitness values
    IFNst_values : List[float]
        IFN strength values
    initial_WT : int
        Initial WT count
    base_config : SimulationConfig
        Base configuration
    n_jobs : int
        Number of parallel jobs
    show_progress : bool
        Whether to show progress bar
    
    Returns
    -------
    Dict[Tuple[float, float], List[SimulationResults]]
        Dictionary mapping (rfWT, IFNst) to results
    """
    configs = []
    
    for rfWT, IFNst in itertools.product(rfWT_values, IFNst_values):
        config = SimulationConfig(
            grid_size=base_config.grid_size,
            rfWT=rfWT,
            rfDIP=0.0,  # No DIPs
            IFNst=IFNst,
            IFNstv=base_config.IFNstv,
            IFNc=base_config.IFNc,
            initial_WT=initial_WT,
            initial_DIP=0,  # No DIPs
            T=base_config.T,
            n_reps=base_config.n_reps,
            seed=base_config.seed,
        )
        configs.append(config)
    
    print(f"Running WT-only controls: {len(configs)} configurations")
    
    results_dict = {}
    
    if n_jobs == 1:
        # Sequential execution
        if show_progress:
            configs_iter = tqdm(configs, desc="WT-only controls")
        else:
            configs_iter = configs
        
        for config in configs_iter:
            key = (config.rfWT, config.IFNst)
            results = run_replicates(config)
            results_dict[key] = results
    
    else:
        # Parallel execution
        with ProcessPoolExecutor(max_workers=n_jobs) as executor:
            future_to_config = {
                executor.submit(_run_config_wrapper, config): config
                for config in configs
            }
            
            if show_progress:
                futures_iter = tqdm(
                    as_completed(future_to_config),
                    total=len(future_to_config),
                    desc="WT-only controls"
                )
            else:
                futures_iter = as_completed(future_to_config)
            
            for future in futures_iter:
                config = future_to_config[future]
                try:
                    results = future.result()
                    key = (config.rfWT, config.IFNst)
                    results_dict[key] = results
                except Exception as exc:
                    print(f"Configuration {(config.rfWT, config.IFNst)} generated exception: {exc}")
    
    return results_dict


def run_single_condition(
    rfWT: float,
    rfDIP: float,
    IFNst: float,
    initial_WT: int,
    initial_DIP: int,
    base_config: SimulationConfig,
    n_reps: int = None,
    save_snapshots: List[int] = None,
) -> List[SimulationResults]:
    """
    Run simulations for a single parameter condition.
    
    Parameters
    ----------
    rfWT : float
        WT reproduction fitness
    rfDIP : float
        DIP reproduction fitness
    IFNst : float
        IFN strength
    initial_WT : int
        Initial WT count
    initial_DIP : int
        Initial DIP count
    base_config : SimulationConfig
        Base configuration
    n_reps : int, optional
        Number of replicates (defaults to base_config.n_reps)
    save_snapshots : List[int], optional
        Time points to save snapshots
    
    Returns
    -------
    List[SimulationResults]
        List of replicate results
    """
    config = SimulationConfig(
        grid_size=base_config.grid_size,
        rfWT=rfWT,
        rfDIP=rfDIP,
        IFNst=IFNst,
        IFNstv=base_config.IFNstv,
        IFNc=base_config.IFNc,
        initial_WT=initial_WT,
        initial_DIP=initial_DIP,
        T=base_config.T,
        n_reps=n_reps if n_reps is not None else base_config.n_reps,
        seed=base_config.seed,
    )
    
    return run_replicates(config, n_reps=n_reps, save_snapshots=save_snapshots)


class ExperimentManager:
    """
    Manager class for running and organizing experiments.
    
    Parameters
    ----------
    base_config : SimulationConfig
        Base simulation configuration
    """
    
    def __init__(self, base_config: SimulationConfig):
        self.base_config = base_config
        self.results = {}
        self.wt_only_controls = {}
    
    def run_full_sweep(
        self,
        rfWT_values: List[float],
        rfDIP_values: List[float],
        IFNst_values: List[float],
        initial_conditions: List[Tuple[int, int]],
        n_jobs: int = 1,
        save_snapshots: List[int] = None,
    ):
        """
        Run full parameter sweep and organize results.
        
        Parameters
        ----------
        rfWT_values : List[float]
            WT reproduction fitness values
        rfDIP_values : List[float]
            DIP reproduction fitness values
        IFNst_values : List[float]
            IFN strength values
        initial_conditions : List[Tuple[int, int]]
            Initial (WT, DIP) conditions
        n_jobs : int
            Number of parallel jobs
        save_snapshots : List[int], optional
            Time points to save snapshots
        """
        sweep_config = ParameterSweepConfig(
            rfWT_values=rfWT_values,
            rfDIP_values=rfDIP_values,
            IFNst_values=IFNst_values,
            initial_conditions=initial_conditions,
            base_config=self.base_config,
            n_jobs=n_jobs,
        )
        
        self.results = run_parameter_sweep(
            sweep_config,
            save_snapshots=save_snapshots,
        )
        
        return self.results
    
    def run_wt_only_controls_for_nwtnorm(
        self,
        rfWT_values: List[float],
        IFNst_values: List[float],
        initial_WT_values: List[int],
        n_jobs: int = 1,
    ):
        """
        Run WT-only control simulations for NWTNorm calculations.
        
        Parameters
        ----------
        rfWT_values : List[float]
            WT reproduction fitness values
        IFNst_values : List[float]
            IFN strength values
        initial_WT_values : List[int]
            Initial WT counts to test
        n_jobs : int
            Number of parallel jobs
        """
        for init_WT in initial_WT_values:
            controls = run_wt_only_controls(
                rfWT_values=rfWT_values,
                IFNst_values=IFNst_values,
                initial_WT=init_WT,
                base_config=self.base_config,
                n_jobs=n_jobs,
            )
            
            # Store with initial_WT as additional key
            for (rfWT, IFNst), results in controls.items():
                key = (rfWT, IFNst, init_WT)
                self.wt_only_controls[key] = results
        
        return self.wt_only_controls
    
    def get_organized_results(self):
        """Get results organized by condition."""
        return organize_results_by_condition(self.results)

