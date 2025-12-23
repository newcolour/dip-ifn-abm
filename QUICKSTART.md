# DIP-IFN ABM Quick Start Guide

Welcome to the DIP-IFN Agent-Based Model! This guide will get you up and running quickly.

## Installation

1. **Install dependencies:**
   ```bash
   cd /home/simone-bianco/Work/Sara
   pip install -r requirements.txt
   ```

2. **Install the package:**
   ```bash
   pip install -e .
   ```

## Quick Examples

### Example 1: Run a Simple Simulation

```python
from dip_ifn_abm import SimulationConfig, run_simulation

# Configure simulation
config = SimulationConfig(
    rfWT=16.0,           # WT reproduction fitness
    rfDIP=20.0,          # DIP reproduction fitness
    IFNst=0.0,           # No interferon (0, 1, 250, or 500)
    initial_WT=10,       # Initial WT viruses
    initial_DIP=100,     # Initial DIPs
    T=360,               # 15 days (360 hours)
    seed=42,
)

# Run simulation
result = run_simulation(config)

# Access results
print(f"Peak WT load: {result.WT_total.max():,.0f}")
print(f"Peak DIP load: {result.DIP_total.max():,.0f}")
```

### Example 2: Run with Multiple Replicates

```python
from dip_ifn_abm import run_replicates
from dip_ifn_abm.metrics import aggregate_replicates

# Run 10 replicates
results = run_replicates(config, n_reps=10)

# Aggregate statistics
stats = aggregate_replicates(results)

# Plot with error bars
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))
plt.plot(stats['time'], stats['WT_mean'], label='WT')
plt.fill_between(
    stats['time'],
    stats['WT_mean'] - stats['WT_std'],
    stats['WT_mean'] + stats['WT_std'],
    alpha=0.2
)
plt.xlabel('Time (hours)')
plt.ylabel('Viral Load')
plt.yscale('log')
plt.legend()
plt.show()
```

### Example 3: Command-Line Interface

Run from terminal:

```bash
# Single simulation
python -m dip_ifn_abm.cli run \
  --rfWT 16 \
  --rfDIP 20 \
  --IFNst 0 \
  --initial-WT 10 \
  --initial-DIP 100 \
  --reps 10 \
  --output results/sim1.h5 \
  --plot

# Parameter sweep
python -m dip_ifn_abm.cli sweep \
  --rfWT 8,12,16,20,24 \
  --rfDIP 8,12,16,20,24 \
  --IFNst 0,1 \
  --initial-conditions "10,100" \
  --reps 5 \
  --n-jobs 4 \
  --output results/sweep/

# Generate plot
python -m dip_ifn_abm.cli plot \
  --input results/sim1.h5 \
  --output figures/viral_load.png
```

### Example 4: Parameter Sweep

```python
from dip_ifn_abm import ParameterSweepConfig
from dip_ifn_abm.experiments import run_parameter_sweep

# Configure sweep
sweep_config = ParameterSweepConfig(
    rfWT_values=[8, 12, 16, 20, 24],
    rfDIP_values=[8, 12, 16, 20, 24],
    IFNst_values=[0, 1],
    initial_conditions=[(10, 100)],
    base_config=config,
    n_jobs=4,  # Use 4 CPU cores
)

# Run sweep
results_dict = run_parameter_sweep(sweep_config)

# Save results
from dip_ifn_abm.io import save_sweep_results
save_sweep_results(results_dict, 'results/sweep/')
```

### Example 5: Generate Heatmaps

```python
from dip_ifn_abm.metrics import build_time_wt_greater_dip_heatmap
from dip_ifn_abm.plotting import plot_heatmap

# Build heatmap
rfWT_values = [8, 12, 16, 20, 24]
rfDIP_values = [8, 12, 16, 20, 24]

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

## Testing

Run tests to verify installation:

```bash
python tests/test_basic_dynamics.py
```

Expected output:
```
Running basic dynamics tests...

✓ Config validation test passed
✓ Periodic boundary conditions test passed
✓ DIP dependency test passed
✓ Reproduction test passed
✓ IFN protection test passed: X,XXX < X,XXX

✅ All tests passed!
```

## Jupyter Notebooks

Interactive tutorials are available in `dip_ifn_abm/notebooks/`:

1. **01_basic_simulation.ipynb** - Introduction and basic usage
2. **02_parameter_sweep.ipynb** - Parameter sweeps and heatmaps

Start Jupyter:
```bash
cd dip_ifn_abm/notebooks
jupyter notebook
```

## Key Parameters

### Reproduction Fitness
- `rfWT`: WT reproduction rate (agents produced per agent per lysis)
- `rfDIP`: DIP reproduction rate
- Typical values: 4-40 (paper uses 4, 8, 12, ..., 40)

### Interferon
- `IFNst`: IFN strength
  - 0 = No interferon
  - 1 = Very strong (most cells protected)
  - 250 = Medium protection
  - 500 = Weak protection

### Initial Conditions
- `initial_WT`: Initial WT count per cell in 3×3 infection region
- `initial_DIP`: Initial DIP count per cell
- Paper uses ratios: 0.01 (1:100), 0.1 (10:100), 1.0 (100:100)

### Simulation
- `T`: Total time in hours (default: 360 = 15 days)
- `grid_size`: Lattice size (default: 1000×1000)
- `n_reps`: Number of stochastic replicates (default: 10)

## Performance Tips

1. **Parallel execution**: Set `n_jobs > 1` for parameter sweeps
2. **Reduce grid size**: Use `grid_size=500` for quick tests
3. **Fewer replicates**: Use `n_reps=3-5` for prototyping
4. **HDF5 format**: Use HDF5 (`.h5`) for efficient storage

## Common Workflows

### Reproduce Paper Figure 1

```python
# No IFN, no DIPs
results_1 = run_replicates(SimulationConfig(
    rfWT=16, rfDIP=0, IFNst=0, initial_WT=10, initial_DIP=0, n_reps=10
))

# Strong IFN, no DIPs
results_2 = run_replicates(SimulationConfig(
    rfWT=16, rfDIP=0, IFNst=1, initial_WT=10, initial_DIP=0, n_reps=10
))

# No IFN, with DIPs
results_3 = run_replicates(SimulationConfig(
    rfWT=16, rfDIP=20, IFNst=0, initial_WT=10, initial_DIP=100, n_reps=10
))

# Strong IFN, with DIPs
results_4 = run_replicates(SimulationConfig(
    rfWT=16, rfDIP=20, IFNst=1, initial_WT=10, initial_DIP=100, n_reps=10
))

# Plot
from dip_ifn_abm.plotting import plot_figure_1
plot_figure_1(results_1, results_2, results_3, results_4, save_path='fig1.png')
```

### Full Parameter Sweep (Like Paper)

```python
# Warning: This is computationally intensive!
# ~12,000 simulations × 10 replicates = 120,000 runs

sweep_config = ParameterSweepConfig(
    rfWT_values=[4, 8, 12, 16, 20, 24, 28, 32, 36, 40],
    rfDIP_values=[4, 8, 12, 16, 20, 24, 28, 32, 36, 40],
    IFNst_values=[0, 1, 250, 500],
    initial_conditions=[(1, 100), (10, 100), (100, 100)],
    base_config=SimulationConfig(T=360, n_reps=10),
    n_jobs=8,  # Use all cores
)

results = run_parameter_sweep(sweep_config)
save_sweep_results(results, 'results/full_sweep/')
```

Estimated time: 10-50 hours depending on hardware.

## Need Help?

- **Documentation**: See `README.md` for full details
- **Examples**: Check `dip_ifn_abm/notebooks/`
- **Tests**: Run `tests/test_basic_dynamics.py`
- **Issues**: [Contact information or GitHub issues]

## Next Steps

1. Run the test suite: `python tests/test_basic_dynamics.py`
2. Try the basic notebook: `dip_ifn_abm/notebooks/01_basic_simulation.ipynb`
3. Explore parameter sweeps: `dip_ifn_abm/notebooks/02_parameter_sweep.ipynb`
4. Run your own simulations with custom parameters!

Happy modeling! 🦠🧬

