"""
Metrics and analysis functions for DIP-IFN simulations.
"""

import numpy as np
from typing import List, Dict, Tuple
from .simulation import SimulationResults


def compute_NWTrel(WT_total: np.ndarray, DIP_total: np.ndarray, epsilon: float = 1e-10) -> np.ndarray:
    """
    Compute relative WT population metric.
    
    NWTrel = (NWT - NDIP) / (NWT + NDIP + epsilon)
    
    Parameters
    ----------
    WT_total : np.ndarray
        Total WT count over time
    DIP_total : np.ndarray
        Total DIP count over time
    epsilon : float
        Small value to avoid division by zero
    
    Returns
    -------
    np.ndarray
        NWTrel values over time
    """
    numerator = WT_total - DIP_total
    denominator = WT_total + DIP_total + epsilon
    return numerator / denominator


def compute_NWTNorm(
    WT_with_DIPs: np.ndarray,
    WT_without_DIPs: np.ndarray,
    epsilon: float = 1e-10
) -> np.ndarray:
    """
    Compute normalized WT population comparing with vs without DIPs.
    
    NWTNorm = NWT_with_DIPs / (NWT_without_DIPs + epsilon)
    
    Parameters
    ----------
    WT_with_DIPs : np.ndarray
        WT count over time with DIPs present
    WT_without_DIPs : np.ndarray
        WT count over time without DIPs
    epsilon : float
        Small value to avoid division by zero
    
    Returns
    -------
    np.ndarray
        NWTNorm values over time
    """
    return WT_with_DIPs / (WT_without_DIPs + epsilon)


def aggregate_replicates(results: List[SimulationResults]) -> Dict[str, np.ndarray]:
    """
    Aggregate statistics across multiple replicates.
    
    Parameters
    ----------
    results : List[SimulationResults]
        List of simulation results
    
    Returns
    -------
    Dict[str, np.ndarray]
        Dictionary with 'time', 'WT_mean', 'WT_std', 'DIP_mean', 'DIP_std'
    """
    if len(results) == 0:
        raise ValueError("No results to aggregate")
    
    # Stack time series
    time = results[0].time
    wt_series = np.stack([r.WT_total for r in results], axis=0)
    dip_series = np.stack([r.DIP_total for r in results], axis=0)
    
    return {
        'time': time,
        'WT_mean': np.mean(wt_series, axis=0),
        'WT_std': np.std(wt_series, axis=0),
        'WT_sem': np.std(wt_series, axis=0) / np.sqrt(len(results)),
        'DIP_mean': np.mean(dip_series, axis=0),
        'DIP_std': np.std(dip_series, axis=0),
        'DIP_sem': np.std(dip_series, axis=0) / np.sqrt(len(results)),
    }


def compute_time_wt_greater_dip(results: List[SimulationResults]) -> Dict[str, float]:
    """
    Compute statistics for time when WT > DIP across replicates.
    
    Parameters
    ----------
    results : List[SimulationResults]
        List of simulation results
    
    Returns
    -------
    Dict[str, float]
        Dictionary with 'mean', 'std', 'min', 'max'
    """
    times = [r.get_time_wt_greater_dip() for r in results]
    times_array = np.array(times)
    
    return {
        'mean': np.mean(times_array),
        'std': np.std(times_array),
        'min': np.min(times_array),
        'max': np.max(times_array),
        'median': np.median(times_array),
    }


def compute_extinction_statistics(results: List[SimulationResults]) -> Dict[str, float]:
    """
    Compute extinction time statistics across replicates.
    
    Parameters
    ----------
    results : List[SimulationResults]
        List of simulation results
    
    Returns
    -------
    Dict[str, float]
        Dictionary with extinction statistics
    """
    extinction_times = [r.get_extinction_time() for r in results]
    extinction_times_array = np.array(extinction_times)
    
    # Count extinctions (finite times)
    extinct = np.isfinite(extinction_times_array)
    n_extinct = np.sum(extinct)
    extinction_rate = n_extinct / len(results)
    
    stats = {
        'extinction_rate': extinction_rate,
        'n_extinct': int(n_extinct),
        'n_total': len(results),
    }
    
    if n_extinct > 0:
        stats['mean_time'] = np.mean(extinction_times_array[extinct])
        stats['std_time'] = np.std(extinction_times_array[extinct])
        stats['min_time'] = np.min(extinction_times_array[extinct])
        stats['max_time'] = np.max(extinction_times_array[extinct])
    
    return stats


def compute_peak_viral_load(results: List[SimulationResults]) -> Dict[str, Dict[str, float]]:
    """
    Compute peak viral load statistics.
    
    Parameters
    ----------
    results : List[SimulationResults]
        List of simulation results
    
    Returns
    -------
    Dict[str, Dict[str, float]]
        Dictionary with 'WT' and 'DIP' subdictionaries containing peak statistics
    """
    wt_peaks = [np.max(r.WT_total) for r in results]
    dip_peaks = [np.max(r.DIP_total) for r in results]
    
    wt_peak_times = [r.time[np.argmax(r.WT_total)] for r in results]
    dip_peak_times = [r.time[np.argmax(r.DIP_total)] for r in results]
    
    return {
        'WT': {
            'mean_peak': np.mean(wt_peaks),
            'std_peak': np.std(wt_peaks),
            'mean_time': np.mean(wt_peak_times),
            'std_time': np.std(wt_peak_times),
        },
        'DIP': {
            'mean_peak': np.mean(dip_peaks),
            'std_peak': np.std(dip_peaks),
            'mean_time': np.mean(dip_peak_times),
            'std_time': np.std(dip_peak_times),
        },
    }


def compute_NWTrel_timeseries(results: List[SimulationResults]) -> Dict[str, np.ndarray]:
    """
    Compute NWTrel time series with statistics across replicates.
    
    Parameters
    ----------
    results : List[SimulationResults]
        List of simulation results
    
    Returns
    -------
    Dict[str, np.ndarray]
        Dictionary with 'time', 'mean', 'std', 'sem'
    """
    time = results[0].time
    nwtrel_series = np.stack([
        compute_NWTrel(r.WT_total, r.DIP_total) for r in results
    ], axis=0)
    
    return {
        'time': time,
        'mean': np.mean(nwtrel_series, axis=0),
        'std': np.std(nwtrel_series, axis=0),
        'sem': np.std(nwtrel_series, axis=0) / np.sqrt(len(results)),
    }


def compute_NWTNorm_from_results(
    results_with_dips: List[SimulationResults],
    results_without_dips: List[SimulationResults],
) -> Dict[str, np.ndarray]:
    """
    Compute NWTNorm time series comparing with vs without DIPs.
    
    Parameters
    ----------
    results_with_dips : List[SimulationResults]
        Results with DIPs present
    results_without_dips : List[SimulationResults]
        Results without DIPs (WT only)
    
    Returns
    -------
    Dict[str, np.ndarray]
        Dictionary with 'time', 'mean', 'std', 'sem'
    """
    if len(results_with_dips) != len(results_without_dips):
        raise ValueError("Must have same number of replicates for with/without DIPs")
    
    time = results_with_dips[0].time
    nwtnorm_series = np.stack([
        compute_NWTNorm(r_with.WT_total, r_without.WT_total)
        for r_with, r_without in zip(results_with_dips, results_without_dips)
    ], axis=0)
    
    return {
        'time': time,
        'mean': np.mean(nwtnorm_series, axis=0),
        'std': np.std(nwtnorm_series, axis=0),
        'sem': np.std(nwtnorm_series, axis=0) / np.sqrt(len(results_with_dips)),
    }


def build_heatmap_data(
    results_dict: Dict[Tuple[float, float], List[SimulationResults]],
    metric_func,
    rfWT_values: List[float],
    rfDIP_values: List[float],
) -> np.ndarray:
    """
    Build 2D heatmap data from parameter sweep results.
    
    Parameters
    ----------
    results_dict : Dict[Tuple[float, float], List[SimulationResults]]
        Dictionary mapping (rfWT, rfDIP) to list of results
    metric_func : callable
        Function to compute metric from list of results (returns scalar)
    rfWT_values : List[float]
        WT reproduction fitness values
    rfDIP_values : List[float]
        DIP reproduction fitness values
    
    Returns
    -------
    np.ndarray
        2D array of shape (len(rfWT_values), len(rfDIP_values))
    """
    heatmap = np.zeros((len(rfWT_values), len(rfDIP_values)))
    
    for i, rfWT in enumerate(rfWT_values):
        for j, rfDIP in enumerate(rfDIP_values):
            key = (rfWT, rfDIP)
            if key in results_dict:
                heatmap[i, j] = metric_func(results_dict[key])
            else:
                heatmap[i, j] = np.nan
    
    return heatmap


def build_time_wt_greater_dip_heatmap(
    results_dict: Dict[Tuple[float, float], List[SimulationResults]],
    rfWT_values: List[float],
    rfDIP_values: List[float],
) -> np.ndarray:
    """
    Build heatmap of time when WT > DIP.
    
    Parameters
    ----------
    results_dict : Dict[Tuple[float, float], List[SimulationResults]]
        Dictionary mapping (rfWT, rfDIP) to list of results
    rfWT_values : List[float]
        WT reproduction fitness values
    rfDIP_values : List[float]
        DIP reproduction fitness values
    
    Returns
    -------
    np.ndarray
        2D heatmap array
    """
    def metric(results):
        stats = compute_time_wt_greater_dip(results)
        return stats['mean']
    
    return build_heatmap_data(results_dict, metric, rfWT_values, rfDIP_values)


def build_NWTNorm_heatmap(
    results_with_dips_dict: Dict[Tuple[float, float], List[SimulationResults]],
    results_without_dips_dict: Dict[float, List[SimulationResults]],
    rfWT_values: List[float],
    rfDIP_values: List[float],
    timepoint: int,
) -> np.ndarray:
    """
    Build heatmap of NWTNorm at a specific timepoint.
    
    Parameters
    ----------
    results_with_dips_dict : Dict[Tuple[float, float], List[SimulationResults]]
        Dictionary mapping (rfWT, rfDIP) to list of results with DIPs
    results_without_dips_dict : Dict[float, List[SimulationResults]]
        Dictionary mapping rfWT to list of results without DIPs
    rfWT_values : List[float]
        WT reproduction fitness values
    rfDIP_values : List[float]
        DIP reproduction fitness values
    timepoint : int
        Time point to evaluate NWTNorm
    
    Returns
    -------
    np.ndarray
        2D heatmap array
    """
    heatmap = np.zeros((len(rfWT_values), len(rfDIP_values)))
    
    for i, rfWT in enumerate(rfWT_values):
        for j, rfDIP in enumerate(rfDIP_values):
            key_with = (rfWT, rfDIP)
            key_without = rfWT
            
            if key_with in results_with_dips_dict and key_without in results_without_dips_dict:
                results_with = results_with_dips_dict[key_with]
                results_without = results_without_dips_dict[key_without]
                
                # Compute NWTNorm at timepoint for each replicate pair
                nwtnorm_values = []
                for r_with, r_without in zip(results_with, results_without):
                    idx = np.argmin(np.abs(r_with.time - timepoint))
                    nwtnorm = compute_NWTNorm(
                        r_with.WT_total[idx:idx+1],
                        r_without.WT_total[idx:idx+1]
                    )[0]
                    nwtnorm_values.append(nwtnorm)
                
                heatmap[i, j] = np.mean(nwtnorm_values)
            else:
                heatmap[i, j] = np.nan
    
    return heatmap

