# Example Notebooks

This directory contains Jupyter notebooks demonstrating how to use the DIP-IFN agent-based model package.

## Notebooks

### 01_basic_simulation.ipynb
Introduction to running simulations:
- Single simulation runs
- Multiple replicates
- Comparing different conditions
- Computing basic metrics

### 02_parameter_sweep.ipynb
Parameter sweep analysis:
- Running parameter sweeps
- Building heatmaps
- Comparing IFN conditions
- Saving and loading results

### 03_reproduce_figure1.ipynb (TODO)
Reproducing Figure 1 from the paper:
- WT viral load with/without IFN
- WT viral load with/without DIPs
- Effect of interferon on dynamics

### 04_reproduce_figures.ipynb (TODO)
Reproducing additional figures:
- Figure 2: Effect of rfDIP variations
- Figure 3: Time when WT > DIP heatmaps
- Figure 4: NWTNorm heatmaps
- Supplementary figures

## Getting Started

1. Install the package and dependencies:
   ```bash
   pip install -e ..
   ```

2. Start Jupyter:
   ```bash
   jupyter notebook
   ```

3. Open and run the notebooks in order

## Notes

- Notebooks 01-02 use smaller parameter ranges for quick exploration
- Full paper reproduction (notebooks 03-04) requires more computational resources
- Consider using parallel execution (`n_jobs > 1`) for large sweeps
- Reduce `grid_size` or `n_reps` for faster prototyping

## Requirements

All notebooks require the core dependencies:
- numpy
- scipy
- matplotlib
- h5py
- tqdm

Plus Jupyter:
- jupyter
- notebook
- ipywidgets

