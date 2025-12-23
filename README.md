# DIP-IFN Agent-Based Model

A comprehensive Python package for simulating defective interfering particles (DIPs) and interferon (IFN) dynamics in viral infections using a 2D agent-based model.

## Overview

This package implements the framework described in the DIP-IFN dynamics paper, enabling:
- 2D spatial agent-based modeling on a 1000×1000 lattice
- Simulation of wild-type (WT) virus and DIP dynamics
- Interferon generation, diffusion, and protection mechanisms
- Large-scale parameter sweeps across reproduction fitness and IFN strength
- Computation of key metrics (NWTrel, NWTNorm)
- Reproduction of figures from the original paper

## Features

- **Flexible Configuration**: Easy-to-use configuration system for simulations
- **Parallel Execution**: Multi-core support for parameter sweeps
- **Multiple Output Formats**: HDF5, pickle, and CSV export
- **Comprehensive Plotting**: Built-in functions to reproduce paper figures
- **Command-Line Interface**: Run simulations directly from the terminal
- **Python API**: Full programmatic access for custom analyses

## Installation

### Requirements

- Python 3.8+
- NumPy
- SciPy
- Matplotlib
- h5py
- tqdm (for progress bars)
- PyYAML (optional, for config files)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Install Package

```bash
pip install -e .
```

## Quick Start

### Graphical User Interface (GUI) ⭐ NEW!

The easiest way to run simulations - no coding required!

```bash
source venv/bin/activate
python run_gui.py
```

**Features:**
- ✨ Interactive parameter configuration
- 📊 Real-time visualization (viral load, NWTrel)
- 💾 Save data (HDF5, CSV) and plots (PNG, PDF)
- 📋 Load/save configurations
- 📈 Multiple plot types with interactive zoom/pan
- 📝 Status logging and progress tracking

See **[GUI_GUIDE.md](GUI_GUIDE.md)** for complete GUI documentation and **[README_GUI.md](README_GUI.md)** for quick reference.

### Python API

```python
from dip_ifn_abm import SimulationConfig, run_simulation

# Create configuration
config = SimulationConfig(
    rfWT=16.0,
    rfDIP=20.0,
    IFNst=1.0,  # Strong interferon
    initial_WT=10,
    initial_DIP=100,
    T=360,  # 15 days
    n_reps=10,
)

# Run simulation
results = run_simulation(config)

# Access results
print(f"Peak WT load: {results.WT_total.max()}")
print(f"Peak DIP load: {results.DIP_total.max()}")
```

### Command-Line Interface

Run a single condition:

```bash
python -m dip_ifn_abm.cli run \
  --rfWT 16 \
  --rfDIP 20 \
  --IFNst 1 \
  --initial-WT 10 \
  --initial-DIP 100 \
  --reps 10 \
  --output results/simulation.h5 \
  --plot
```

Run a parameter sweep:

```bash
python -m dip_ifn_abm.cli sweep \
  --rfWT 4,8,12,16,20,24,28,32,36,40 \
  --rfDIP 4,8,12,16,20,24,28,32,36,40 \
  --IFNst 0,1,250,500 \
  --initial-conditions "1,100;10,100;100,100" \
  --n-jobs 4 \
  --output results/sweep/
```

Generate plots:

```bash
python -m dip_ifn_abm.cli plot \
  --input results/simulation.h5 \
  --output figures/viral_load.png
```

## Model Description

### Grid and Cells

- **Lattice**: 1000×1000 2D grid with periodic boundary conditions
- **Cell capacity**: Maximum 500 agents per cell
- **Burst time**: Gaussian distribution (mean=9h, std=2h), minimum 2h
- **Regeneration**: 24h recovery period after cell lysis

### Agents

- **Wild-type (WT)**: Fully functional virus with reproduction fitness `rfWT`
- **DIPs**: Defective particles with reproduction fitness `rfDIP`
- **DIP dependency**: DIPs require ≥5 WT in the same cell to survive

### Interferon

- **Generation**: Infected cells generate IFN at concentration `IFNc=100`
- **Diffusion**: IFN spreads to 8 neighbors via convolution
- **Protection**: Cells with IFN above threshold are protected from infection
- **Strength**: Parameter `IFNst` controls protection (0=none, 1=strong, 500=weak)

### Simulation

- **Time step**: 1 hour
- **Duration**: 360 steps (15 days)
- **Initial infection**: 3×3 block at grid center
- **Stochastic**: Multiple replicates with different random seeds

## Key Metrics

### NWTrel - Relative WT Population

Measures the balance between WT and DIP:

```
NWTrel = (N_WT - N_DIP) / (N_WT + N_DIP)
```

- NWTrel > 0: WT dominates
- NWTrel < 0: DIP dominates
- Time when NWTrel crosses 0 indicates WT takeover

### NWTNorm - Normalized WT Load

Compares WT load with vs. without DIPs:

```
NWTNorm = N_WT(with DIPs) / N_WT(without DIPs)
```

- NWTNorm < 1: DIPs suppress WT
- NWTNorm ≈ 1: DIPs have little effect
- NWTNorm > 1: DIPs enable higher WT loads

## Package Structure

```
dip_ifn_abm/
├── __init__.py           # Package initialization
├── config.py             # Configuration classes
├── grid.py               # Grid and cell management
├── interferon.py         # IFN generation and diffusion
├── simulation.py         # Core simulation loop
├── experiments.py        # Parameter sweep orchestration
├── metrics.py            # Metric calculations
├── plotting.py           # Figure reproduction
├── io.py                 # Save/load utilities
├── cli.py                # Command-line interface
└── notebooks/            # Example Jupyter notebooks
    ├── 01_basic_simulation.ipynb
    ├── 02_parameter_sweep.ipynb
    ├── 03_reproduce_figure1.ipynb
    └── 04_reproduce_figures.ipynb
```

## Example Workflows

### 1. Basic Simulation

```python
from dip_ifn_abm import SimulationConfig, run_replicates
from dip_ifn_abm.metrics import aggregate_replicates
from dip_ifn_abm.plotting import plot_viral_load_timeseries

# Configure and run
config = SimulationConfig(rfWT=16, rfDIP=20, IFNst=0)
results = run_replicates(config, n_reps=10)

# Analyze
stats = aggregate_replicates(results)
print(f"Peak WT: {stats['WT_mean'].max():.0f}")

# Visualize
plot_viral_load_timeseries([results], labels=['Simulation'])
```

### 2. Parameter Sweep

```python
from dip_ifn_abm import ParameterSweepConfig, SimulationConfig
from dip_ifn_abm.experiments import run_parameter_sweep

# Configure sweep
base_config = SimulationConfig(T=360, n_reps=10)
sweep_config = ParameterSweepConfig(
    rfWT_values=[4, 8, 12, 16, 20],
    rfDIP_values=[4, 8, 12, 16, 20],
    IFNst_values=[0, 1, 250, 500],
    initial_conditions=[(10, 100), (100, 100)],
    base_config=base_config,
    n_jobs=4,
)

# Run sweep
results_dict = run_parameter_sweep(sweep_config)

# Save results
from dip_ifn_abm.io import save_sweep_results
save_sweep_results(results_dict, 'results/sweep/')
```

### 3. Generate Heatmaps

```python
from dip_ifn_abm.metrics import build_time_wt_greater_dip_heatmap
from dip_ifn_abm.plotting import plot_heatmap

# Build heatmap data
rfWT_values = [4, 8, 12, 16, 20, 24, 28, 32, 36, 40]
rfDIP_values = [4, 8, 12, 16, 20, 24, 28, 32, 36, 40]

heatmap = build_time_wt_greater_dip_heatmap(
    results_dict,
    rfWT_values,
    rfDIP_values,
)

# Plot
plot_heatmap(
    heatmap,
    rfWT_values,
    rfDIP_values,
    title='Time when WT > DIP',
    cmap='RdYlGn_r',
    cbar_label='Time (hours)',
    save_path='figures/heatmap.png',
)
```

## Performance Considerations

- **Vectorized Operations**: Uses NumPy arrays for efficient grid operations
- **Parallel Sweeps**: Distribute parameter combinations across CPU cores
- **Memory**: ~100 MB per 1000×1000 simulation without spatial snapshots
- **Speed**: ~1-5 minutes per simulation on modern CPU (depends on dynamics)

### Optimization Tips

1. **Use parallel execution** for parameter sweeps (`n_jobs > 1`)
2. **Disable spatial snapshots** unless needed for visualization
3. **Use HDF5 format** for efficient storage of large sweeps
4. **Reduce grid size** for quick prototyping (e.g., 500×500)

## Testing

Run unit tests:

```bash
python -m pytest tests/
```

Run sanity checks:

```bash
python tests/test_basic_dynamics.py
python tests/test_ifn_protection.py
```

## Citation

If you use this package, please cite the original paper:

```
[Citation to be added]
```

## License

[To be determined]

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## Support

For questions and issues:
- Open an issue on GitHub
- Contact: [contact information]

## Acknowledgments

This implementation is based on the framework described in the DIP-IFN dynamics paper and its supplementary materials.

