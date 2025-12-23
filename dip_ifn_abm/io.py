"""
Input/output utilities for saving and loading simulation results.
"""

import numpy as np
import pickle
import json
import h5py
from pathlib import Path
from typing import Dict, List, Tuple, Any

from .simulation import SimulationResults
from .config import SimulationConfig


def save_results_pickle(
    results: List[SimulationResults],
    filepath: str,
):
    """
    Save simulation results to pickle file.
    
    Parameters
    ----------
    results : List[SimulationResults]
        Simulation results
    filepath : str
        Output file path
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'wb') as f:
        pickle.dump(results, f, protocol=pickle.HIGHEST_PROTOCOL)


def load_results_pickle(filepath: str) -> List[SimulationResults]:
    """
    Load simulation results from pickle file.
    
    Parameters
    ----------
    filepath : str
        Input file path
    
    Returns
    -------
    List[SimulationResults]
        Simulation results
    """
    with open(filepath, 'rb') as f:
        return pickle.load(f)


def save_results_hdf5(
    results: List[SimulationResults],
    filepath: str,
):
    """
    Save simulation results to HDF5 file.
    
    Parameters
    ----------
    results : List[SimulationResults]
        Simulation results
    filepath : str
        Output file path
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    with h5py.File(filepath, 'w') as f:
        # Save config from first result
        config = results[0].config
        config_group = f.create_group('config')
        for key, value in config.to_dict().items():
            config_group.attrs[key] = value if value is not None else 'None'
        
        # Save each replicate
        reps_group = f.create_group('replicates')
        for i, result in enumerate(results):
            rep_group = reps_group.create_group(f'rep_{i}')
            rep_group.create_dataset('time', data=result.time)
            rep_group.create_dataset('WT_total', data=result.WT_total)
            rep_group.create_dataset('DIP_total', data=result.DIP_total)
            
            # Save spatial snapshots if present
            if result.spatial_snapshots:
                snap_group = rep_group.create_group('snapshots')
                for t, (wt, dip) in result.spatial_snapshots.items():
                    t_group = snap_group.create_group(f't_{t}')
                    t_group.create_dataset('WT', data=wt, compression='gzip')
                    t_group.create_dataset('DIP', data=dip, compression='gzip')


def load_results_hdf5(filepath: str) -> List[SimulationResults]:
    """
    Load simulation results from HDF5 file.
    
    Parameters
    ----------
    filepath : str
        Input file path
    
    Returns
    -------
    List[SimulationResults]
        Simulation results
    """
    with h5py.File(filepath, 'r') as f:
        # Load config
        config_dict = {}
        for key, value in f['config'].attrs.items():
            if value == 'None':
                config_dict[key] = None
            else:
                config_dict[key] = value
        config = SimulationConfig.from_dict(config_dict)
        
        # Load replicates
        results = []
        reps_group = f['replicates']
        for rep_name in sorted(reps_group.keys()):
            rep_group = reps_group[rep_name]
            
            time = rep_group['time'][:]
            wt_total = rep_group['WT_total'][:]
            dip_total = rep_group['DIP_total'][:]
            
            # Load snapshots if present
            snapshots = {}
            if 'snapshots' in rep_group:
                snap_group = rep_group['snapshots']
                for t_name in snap_group.keys():
                    t = int(t_name.split('_')[1])
                    wt = snap_group[t_name]['WT'][:]
                    dip = snap_group[t_name]['DIP'][:]
                    snapshots[t] = (wt, dip)
            
            result = SimulationResults(
                time=time,
                WT_total=wt_total,
                DIP_total=dip_total,
                config=config,
                spatial_snapshots=snapshots,
            )
            results.append(result)
        
        return results


def save_sweep_results(
    results_dict: Dict[Tuple, List[SimulationResults]],
    output_dir: str,
    format: str = 'hdf5',
):
    """
    Save parameter sweep results.
    
    Parameters
    ----------
    results_dict : Dict[Tuple, List[SimulationResults]]
        Dictionary mapping parameter tuples to results
    output_dir : str
        Output directory
    format : str
        File format ('hdf5' or 'pickle')
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save metadata
    metadata = {
        'n_conditions': len(results_dict),
        'conditions': [],
    }
    
    for key, results in results_dict.items():
        rfWT, rfDIP, IFNst, init_WT, init_DIP = key
        
        # Create filename
        filename = f'rfWT{rfWT}_rfDIP{rfDIP}_IFN{IFNst}_initWT{init_WT}_initDIP{init_DIP}'
        
        # Save results
        if format == 'hdf5':
            filepath = output_dir / f'{filename}.h5'
            save_results_hdf5(results, str(filepath))
        elif format == 'pickle':
            filepath = output_dir / f'{filename}.pkl'
            save_results_pickle(results, str(filepath))
        else:
            raise ValueError(f"Unknown format: {format}")
        
        # Add to metadata
        metadata['conditions'].append({
            'rfWT': rfWT,
            'rfDIP': rfDIP,
            'IFNst': IFNst,
            'initial_WT': init_WT,
            'initial_DIP': init_DIP,
            'filename': filepath.name,
        })
    
    # Save metadata
    with open(output_dir / 'metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)


def load_sweep_results(
    input_dir: str,
    format: str = 'hdf5',
) -> Dict[Tuple, List[SimulationResults]]:
    """
    Load parameter sweep results.
    
    Parameters
    ----------
    input_dir : str
        Input directory
    format : str
        File format ('hdf5' or 'pickle')
    
    Returns
    -------
    Dict[Tuple, List[SimulationResults]]
        Dictionary mapping parameter tuples to results
    """
    input_dir = Path(input_dir)
    
    # Load metadata
    with open(input_dir / 'metadata.json', 'r') as f:
        metadata = json.load(f)
    
    # Load results
    results_dict = {}
    
    for condition in metadata['conditions']:
        key = (
            condition['rfWT'],
            condition['rfDIP'],
            condition['IFNst'],
            condition['initial_WT'],
            condition['initial_DIP'],
        )
        
        filepath = input_dir / condition['filename']
        
        if format == 'hdf5':
            results = load_results_hdf5(str(filepath))
        elif format == 'pickle':
            results = load_results_pickle(str(filepath))
        else:
            raise ValueError(f"Unknown format: {format}")
        
        results_dict[key] = results
    
    return results_dict


def export_timeseries_csv(
    results: List[SimulationResults],
    output_file: str,
):
    """
    Export time series data to CSV.
    
    Parameters
    ----------
    results : List[SimulationResults]
        Simulation results
    output_file : str
        Output CSV file path
    """
    import csv
    
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow(['replicate', 'time', 'WT_total', 'DIP_total'])
        
        # Data
        for i, result in enumerate(results):
            for t, wt, dip in zip(result.time, result.WT_total, result.DIP_total):
                writer.writerow([i, t, wt, dip])


def save_config_yaml(config: SimulationConfig, filepath: str):
    """
    Save simulation config to YAML file.
    
    Parameters
    ----------
    config : SimulationConfig
        Simulation configuration
    filepath : str
        Output file path
    """
    import yaml
    
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'w') as f:
        yaml.dump(config.to_dict(), f, default_flow_style=False)


def load_config_yaml(filepath: str) -> SimulationConfig:
    """
    Load simulation config from YAML file.
    
    Parameters
    ----------
    filepath : str
        Input file path
    
    Returns
    -------
    SimulationConfig
        Simulation configuration
    """
    import yaml
    
    with open(filepath, 'r') as f:
        config_dict = yaml.safe_load(f)
    
    return SimulationConfig.from_dict(config_dict)

