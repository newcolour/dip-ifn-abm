"""
DIP-IFN Agent-Based Model

A package for simulating defective interfering particles (DIPs) and interferon (IFN)
dynamics in viral infections using a 2D agent-based model.

Based on the framework described in the DIP-IFN dynamics paper.
"""

__version__ = "0.1.0"

from .config import SimulationConfig, ParameterSweepConfig
from .simulation import run_simulation, run_replicates, SimulationResults
from .experiments import run_parameter_sweep, ExperimentManager
from .metrics import compute_NWTrel, compute_NWTNorm, aggregate_replicates

__all__ = [
    "SimulationConfig",
    "ParameterSweepConfig",
    "run_simulation",
    "run_replicates",
    "SimulationResults",
    "run_parameter_sweep",
    "ExperimentManager",
    "compute_NWTrel",
    "compute_NWTNorm",
    "aggregate_replicates",
]


def launch_gui():
    """Launch the graphical user interface."""
    from .gui import launch_gui as _launch_gui
    _launch_gui()

