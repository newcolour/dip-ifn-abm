"""
Plotting functions to reproduce figures from the paper.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib import cm
from typing import List, Dict, Tuple, Optional

from .simulation import SimulationResults
from .metrics import (
    aggregate_replicates,
    compute_NWTrel_timeseries,
    build_time_wt_greater_dip_heatmap,
    build_NWTNorm_heatmap,
)


# Color schemes
COLORS = {
    'WT': '#1f77b4',  # Blue
    'DIP': '#ff7f0e',  # Orange
    'WT_no_IFN': '#2ca02c',  # Green
    'WT_with_IFN': '#d62728',  # Red
}


def plot_viral_load_timeseries(
    results_list: List[List[SimulationResults]],
    labels: List[str],
    colors: List[str] = None,
    title: str = "Viral Load Over Time",
    figsize: Tuple[float, float] = (10, 6),
    log_scale: bool = True,
    show_dip: bool = True,
    ax: plt.Axes = None,
) -> plt.Figure:
    """
    Plot viral load time series for multiple conditions.
    
    Parameters
    ----------
    results_list : List[List[SimulationResults]]
        List of result sets (each set = list of replicates)
    labels : List[str]
        Labels for each result set
    colors : List[str], optional
        Colors for each result set
    title : str
        Plot title
    figsize : Tuple[float, float]
        Figure size
    log_scale : bool
        Whether to use log scale for y-axis
    show_dip : bool
        Whether to show DIP curves
    ax : plt.Axes, optional
        Existing axes to plot on
    
    Returns
    -------
    plt.Figure
        The figure object
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.get_figure()
    
    if colors is None:
        colors = [f'C{i}' for i in range(len(results_list))]
    
    for results, label, color in zip(results_list, labels, colors):
        # Aggregate replicates
        stats = aggregate_replicates(results)
        
        # Plot WT
        ax.plot(
            stats['time'],
            stats['WT_mean'],
            label=f'{label} (WT)',
            color=color,
            linewidth=2,
        )
        ax.fill_between(
            stats['time'],
            stats['WT_mean'] - stats['WT_std'],
            stats['WT_mean'] + stats['WT_std'],
            color=color,
            alpha=0.2,
        )
        
        # Plot DIP if requested
        if show_dip and np.any(stats['DIP_mean'] > 0):
            ax.plot(
                stats['time'],
                stats['DIP_mean'],
                label=f'{label} (DIP)',
                color=color,
                linestyle='--',
                linewidth=2,
            )
            ax.fill_between(
                stats['time'],
                stats['DIP_mean'] - stats['DIP_std'],
                stats['DIP_mean'] + stats['DIP_std'],
                color=color,
                alpha=0.1,
            )
    
    ax.set_xlabel('Time (hours)', fontsize=12)
    ax.set_ylabel('Viral Load', fontsize=12)
    ax.set_title(title, fontsize=14)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    if log_scale:
        ax.set_yscale('log')
    
    plt.tight_layout()
    return fig


def plot_figure_1(
    results_no_ifn_no_dip: List[SimulationResults],
    results_with_ifn_no_dip: List[SimulationResults],
    results_no_ifn_with_dip: List[SimulationResults],
    results_with_ifn_with_dip: List[SimulationResults],
    figsize: Tuple[float, float] = (14, 6),
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Reproduce Figure 1: WT viral load with/without IFN and with/without DIPs.
    
    Parameters
    ----------
    results_no_ifn_no_dip : List[SimulationResults]
        WT only, no IFN
    results_with_ifn_no_dip : List[SimulationResults]
        WT only, with strong IFN
    results_no_ifn_with_dip : List[SimulationResults]
        WT + DIP, no IFN
    results_with_ifn_with_dip : List[SimulationResults]
        WT + DIP, with strong IFN
    figsize : Tuple[float, float]
        Figure size
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(1, 2, figsize=figsize)
    
    # Left panel: Effect of IFN (no DIPs)
    plot_viral_load_timeseries(
        results_list=[results_no_ifn_no_dip, results_with_ifn_no_dip],
        labels=['No IFN', 'With IFN'],
        colors=[COLORS['WT_no_IFN'], COLORS['WT_with_IFN']],
        title='WT Viral Load: Effect of Interferon',
        show_dip=False,
        ax=axes[0],
    )
    
    # Right panel: Effect of DIPs with IFN
    plot_viral_load_timeseries(
        results_list=[results_no_ifn_with_dip, results_with_ifn_with_dip],
        labels=['No IFN', 'With IFN'],
        colors=[COLORS['WT_no_IFN'], COLORS['WT_with_IFN']],
        title='WT Viral Load: Effect of DIPs + Interferon',
        show_dip=True,
        ax=axes[1],
    )
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_rf_sweep(
    results_dict: Dict[Tuple[float, float], List[SimulationResults]],
    rfWT: float,
    rfDIP_values: List[float],
    title: str = "Viral Load vs rfDIP",
    figsize: Tuple[float, float] = (10, 6),
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Plot viral load for varying rfDIP at fixed rfWT.
    
    Parameters
    ----------
    results_dict : Dict[Tuple[float, float], List[SimulationResults]]
        Results dictionary keyed by (rfWT, rfDIP)
    rfWT : float
        Fixed rfWT value
    rfDIP_values : List[float]
        rfDIP values to plot
    title : str
        Plot title
    figsize : Tuple[float, float]
        Figure size
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(1, 2, figsize=figsize)
    
    for rfDIP in rfDIP_values:
        key = (rfWT, rfDIP)
        if key not in results_dict:
            continue
        
        results = results_dict[key]
        stats = aggregate_replicates(results)
        
        # Plot WT
        axes[0].plot(
            stats['time'],
            stats['WT_mean'],
            label=f'rfDIP={rfDIP}',
            linewidth=2,
        )
        axes[0].fill_between(
            stats['time'],
            stats['WT_mean'] - stats['WT_std'],
            stats['WT_mean'] + stats['WT_std'],
            alpha=0.2,
        )
        
        # Plot DIP
        axes[1].plot(
            stats['time'],
            stats['DIP_mean'],
            label=f'rfDIP={rfDIP}',
            linewidth=2,
        )
        axes[1].fill_between(
            stats['time'],
            stats['DIP_mean'] - stats['DIP_std'],
            stats['DIP_mean'] + stats['DIP_std'],
            alpha=0.2,
        )
    
    axes[0].set_xlabel('Time (hours)', fontsize=12)
    axes[0].set_ylabel('WT Viral Load', fontsize=12)
    axes[0].set_title(f'WT Load (rfWT={rfWT})', fontsize=12)
    axes[0].set_yscale('log')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    axes[1].set_xlabel('Time (hours)', fontsize=12)
    axes[1].set_ylabel('DIP Viral Load', fontsize=12)
    axes[1].set_title(f'DIP Load (rfWT={rfWT})', fontsize=12)
    axes[1].set_yscale('log')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    fig.suptitle(title, fontsize=14)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_heatmap(
    data: np.ndarray,
    rfWT_values: List[float],
    rfDIP_values: List[float],
    title: str = "Heatmap",
    cmap: str = 'viridis',
    vmin: float = None,
    vmax: float = None,
    cbar_label: str = "",
    figsize: Tuple[float, float] = (10, 8),
    ax: plt.Axes = None,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Plot a 2D heatmap for parameter sweep results.
    
    Parameters
    ----------
    data : np.ndarray
        2D array of shape (len(rfWT_values), len(rfDIP_values))
    rfWT_values : List[float]
        WT reproduction fitness values
    rfDIP_values : List[float]
        DIP reproduction fitness values
    title : str
        Plot title
    cmap : str
        Colormap name
    vmin : float, optional
        Minimum value for colormap
    vmax : float, optional
        Maximum value for colormap
    cbar_label : str
        Colorbar label
    figsize : Tuple[float, float]
        Figure size
    ax : plt.Axes, optional
        Existing axes
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.get_figure()
    
    im = ax.imshow(
        data,
        cmap=cmap,
        aspect='auto',
        origin='lower',
        vmin=vmin,
        vmax=vmax,
        extent=[
            rfDIP_values[0] - 2,
            rfDIP_values[-1] + 2,
            rfWT_values[0] - 2,
            rfWT_values[-1] + 2,
        ],
    )
    
    ax.set_xlabel('rfDIP', fontsize=12)
    ax.set_ylabel('rfWT', fontsize=12)
    ax.set_title(title, fontsize=14)
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label(cbar_label, fontsize=11)
    
    # Set ticks
    ax.set_xticks(rfDIP_values)
    ax.set_yticks(rfWT_values)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_figure_3(
    results_dict: Dict[Tuple[float, float], List[SimulationResults]],
    rfWT_values: List[float],
    rfDIP_values: List[float],
    IFNst_values: List[float],
    initial_wt_dip_ratios: List[float],
    figsize: Tuple[float, float] = (16, 12),
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Reproduce Figure 3: Heatmaps of time when WT > DIP.
    
    Parameters
    ----------
    results_dict : Dict[Tuple[float, float], List[SimulationResults]]
        Results organized by condition
    rfWT_values : List[float]
        WT reproduction fitness values
    rfDIP_values : List[float]
        DIP reproduction fitness values
    IFNst_values : List[float]
        IFN strength values
    initial_wt_dip_ratios : List[float]
        Initial WT/DIP ratios
    figsize : Tuple[float, float]
        Figure size
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    n_ifn = len(IFNst_values)
    n_ratios = len(initial_wt_dip_ratios)
    
    fig, axes = plt.subplots(n_ifn, n_ratios, figsize=figsize)
    
    if n_ifn == 1:
        axes = axes.reshape(1, -1)
    if n_ratios == 1:
        axes = axes.reshape(-1, 1)
    
    for i, IFNst in enumerate(IFNst_values):
        for j, ratio in enumerate(initial_wt_dip_ratios):
            # Filter results for this condition
            condition_results = {}
            for key, results in results_dict.items():
                rfWT, rfDIP, ifn, init_wt, init_dip = key
                if ifn == IFNst and (init_wt / init_dip if init_dip > 0 else 0) == ratio:
                    condition_results[(rfWT, rfDIP)] = results
            
            # Build heatmap
            heatmap = build_time_wt_greater_dip_heatmap(
                condition_results,
                rfWT_values,
                rfDIP_values,
            )
            
            # Plot
            plot_heatmap(
                heatmap,
                rfWT_values,
                rfDIP_values,
                title=f'IFN={IFNst}, Ratio={ratio}',
                cmap='RdYlGn_r',
                vmin=0,
                vmax=500,
                cbar_label='Time WT > DIP (hours)',
                ax=axes[i, j],
            )
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_NWTrel_timeseries(
    results: List[SimulationResults],
    title: str = "NWTrel Over Time",
    figsize: Tuple[float, float] = (10, 6),
    ax: plt.Axes = None,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Plot NWTrel time series.
    
    Parameters
    ----------
    results : List[SimulationResults]
        Replicate results
    title : str
        Plot title
    figsize : Tuple[float, float]
        Figure size
    ax : plt.Axes, optional
        Existing axes
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.get_figure()
    
    stats = compute_NWTrel_timeseries(results)
    
    ax.plot(stats['time'], stats['mean'], linewidth=2, color='darkblue')
    ax.fill_between(
        stats['time'],
        stats['mean'] - stats['std'],
        stats['mean'] + stats['std'],
        alpha=0.3,
        color='darkblue',
    )
    
    ax.axhline(0, color='black', linestyle='--', alpha=0.5, label='NWTrel = 0')
    
    ax.set_xlabel('Time (hours)', fontsize=12)
    ax.set_ylabel('NWTrel', fontsize=12)
    ax.set_title(title, fontsize=14)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig


def plot_spatial_snapshot(
    wt_counts: np.ndarray,
    dip_counts: np.ndarray,
    title: str = "Spatial Distribution",
    figsize: Tuple[float, float] = (14, 6),
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Plot spatial distribution of WT and DIP on the grid.
    
    Parameters
    ----------
    wt_counts : np.ndarray
        2D array of WT counts
    dip_counts : np.ndarray
        2D array of DIP counts
    title : str
        Plot title
    figsize : Tuple[float, float]
        Figure size
    save_path : str, optional
        Path to save figure
    
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(1, 2, figsize=figsize)
    
    # Plot WT
    im1 = axes[0].imshow(wt_counts, cmap='Blues', origin='lower')
    axes[0].set_title('WT Distribution', fontsize=12)
    axes[0].set_xlabel('X position', fontsize=11)
    axes[0].set_ylabel('Y position', fontsize=11)
    plt.colorbar(im1, ax=axes[0], label='WT count')
    
    # Plot DIP
    im2 = axes[1].imshow(dip_counts, cmap='Oranges', origin='lower')
    axes[1].set_title('DIP Distribution', fontsize=12)
    axes[1].set_xlabel('X position', fontsize=11)
    axes[1].set_ylabel('Y position', fontsize=11)
    plt.colorbar(im2, ax=axes[1], label='DIP count')
    
    fig.suptitle(title, fontsize=14)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

