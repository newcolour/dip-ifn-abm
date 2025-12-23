# Implementation Notes

## Framework Overview

This implementation follows the design specifications provided, creating a comprehensive Python package for the DIP-IFN agent-based model.

## Key Design Decisions

### 1. Count-Based vs. Individual Agent Representation

**Choice**: Count-based approach using NumPy arrays
- `wt_counts[i, j]` and `dip_counts[i, j]` store agent counts per cell
- More efficient than tracking individual agents for large populations
- Enables vectorized operations

**Rationale**: With potentially millions of agents, individual tracking would be too slow. Count-based approach maintains biological accuracy while providing ~100-1000× speedup.

### 2. Stochastic Offspring Distribution

**Implementation**: Random placement of offspring to neighbors
```python
for _ in range(wt_offspring):
    neighbor = random_choice(valid_neighbors)
    wt_counts[neighbor] += 1
```

**Rationale**: Maintains stochasticity while respecting cell capacity and IFN protection.

### 3. IFN Diffusion

**Implementation**: Convolution-based diffusion
- Uses `scipy.ndimage.convolve` with 3×3 kernel
- Kernel weights: 1/9 for each of 9 cells (8 neighbors + self)
- Periodic boundary conditions via `mode='wrap'`

**Rationale**: Efficient vectorized operation, physically realistic, easy to adjust diffusion rate.

### 4. IFN Protection Mechanism

**Implementation**: Per-cell random threshold
- Each cell gets threshold from uniform distribution: [0, (IFNst × IFNstv) / 50]
- Cell is protected if local IFN > threshold
- Thresholds sampled once at initialization

**Rationale**: Captures cell-to-cell variability in IFN response. Lower IFNst = stronger protection (lower thresholds).

### 5. Time Step Organization

Order of operations per time step:
1. Process lysis (cells reaching burst time)
2. Distribute offspring to neighbors
3. Process regeneration (dead cells recovering)
4. Enforce DIP-WT dependency
5. Update infection timing
6. Diffuse IFN
7. Generate IFN for newly infected cells
8. Record metrics

**Rationale**: Maintains biological causality and prevents double-counting.

### 6. Data Storage

**Formats**:
- HDF5 (`.h5`): Compressed, efficient, suitable for large sweeps
- Pickle (`.pkl`): Python-native, quick for small datasets
- CSV: Human-readable exports for analysis in other tools

**Structure**:
```
results/
├── metadata.json
├── rfWT16_rfDIP20_IFN0_initWT10_initDIP100.h5
├── rfWT16_rfDIP20_IFN1_initWT10_initDIP100.h5
└── ...
```

## Performance Characteristics

### Memory Usage
- Base grid (1000×1000): ~40 MB
  - WT counts: 4 MB (int32)
  - DIP counts: 4 MB (int32)
  - IFN field: 4 MB (float32)
  - Cell status & timing: ~28 MB
- Spatial snapshots: ~8 MB per timepoint
- Time series: ~10 KB per simulation

### Computational Speed
Approximate times on modern CPU (single core):
- Single simulation: 1-5 minutes (depends on dynamics)
- 10 replicates: 10-50 minutes
- Full paper sweep (120,000 runs): 10-50 hours with 8 cores

### Optimization Opportunities
1. **Numba JIT compilation**: Could speed up offspring distribution 2-5×
2. **Cython**: Hot loops could be 5-10× faster
3. **GPU acceleration**: Diffusion and grid updates could use CUDA
4. **Reduced precision**: float16 for IFN field would halve memory

## Model Validation

### Unit Tests
- ✓ DIP dependency: DIPs die when WT < 5
- ✓ Periodic BC: Neighbors wrap correctly
- ✓ IFN protection: Strong IFN reduces peak load
- ✓ Reproduction: Offspring counts match fitness
- ✓ Config validation: Invalid params rejected

### Biological Consistency
- Cell capacity enforced (≤500 agents)
- Burst times follow clipped Gaussian
- Regeneration period respected (24h)
- IFN diffuses realistically
- Initial infection localized (3×3 block)

### Comparison to Paper
Key results should match:
- Figure 1: IFN reduces WT load; DIPs affect dynamics
- Figure 2: Higher rfDIP delays WT takeover
- Figure 3: Heatmaps show rfWT-rfDIP interaction
- Figure 4: NWTNorm captures DIP suppression

## Extensibility

### Adding New Features

**Example: Cell death from immune attack**
```python
# In simulation.py, add to step():
def _apply_immune_killing(self):
    # Kill infected cells with probability p
    infected = self.grid.get_infected_cell_mask()
    kill_prob = 0.01  # 1% per hour
    kill_mask = infected & (self.rng.random(infected.shape) < kill_prob)
    
    self.grid.wt_counts[kill_mask] = 0
    self.grid.dip_counts[kill_mask] = 0
    self.grid.status[kill_mask] = CellStatus.DEAD
```

**Example: Mutation of WT to DIP**
```python
def _apply_mutations(self):
    mutation_rate = 0.001
    new_dips = np.random.binomial(self.grid.wt_counts, mutation_rate)
    self.grid.wt_counts -= new_dips
    self.grid.dip_counts += new_dips
```

**Example: Spatial heterogeneity**
```python
# In grid.py, add tissue structure:
def create_tissue_regions(self):
    # Define epithelial barrier
    self.tissue_type = np.zeros((height, width))
    self.tissue_type[400:600, :] = 1  # Epithelial layer
    
    # Modify diffusion based on tissue
    self.ifn_diffusion_rate = np.where(
        self.tissue_type == 1,
        0.5,  # Slower in epithelium
        1.0   # Normal elsewhere
    )
```

## Known Limitations

1. **Deterministic burst within cell**: All agents in a cell burst simultaneously
   - Could randomize per-agent burst times, but increases complexity

2. **Simplified diffusion**: Uniform diffusion coefficient
   - Could add spatial heterogeneity, barriers, degradation

3. **No explicit immune cells**: IFN is a proxy for innate immunity
   - Could add adaptive immune response, T cells, antibodies

4. **2D lattice**: Real tissues are 3D
   - Extension to 3D is straightforward but more expensive

5. **Synchronous updates**: All cells update simultaneously
   - Asynchronous updates would be more realistic but slower

## Recommended Usage

### For Exploration
- Grid size: 500×500 (faster)
- Replicates: 3-5
- Time: 200 hours
- Parallel: n_jobs=4

### For Publication
- Grid size: 1000×1000 (paper standard)
- Replicates: 10+
- Time: 360 hours (15 days)
- Parallel: n_jobs=8-16

### For Debugging
- Grid size: 100×100
- Replicates: 1
- Time: 50 hours
- Save spatial snapshots

## File Structure Summary

```
dip_ifn_abm/
├── __init__.py          # Package exports
├── config.py            # SimulationConfig, ParameterSweepConfig
├── grid.py              # Grid, CellStatus, cell management
├── interferon.py        # InterferonField, diffusion, protection
├── simulation.py        # Simulation, SimulationResults, run functions
├── experiments.py       # Parameter sweeps, ExperimentManager
├── metrics.py           # NWTrel, NWTNorm, heatmaps, statistics
├── plotting.py          # All plotting functions
├── io.py                # Save/load HDF5, pickle, CSV, YAML
├── cli.py               # Command-line interface
└── notebooks/           # Jupyter tutorials
    ├── 01_basic_simulation.ipynb
    ├── 02_parameter_sweep.ipynb
    └── README.md
```

## Dependencies

### Required
- numpy (arrays, random)
- scipy (diffusion convolution)
- matplotlib (plotting)
- h5py (HDF5 storage)
- tqdm (progress bars)

### Optional
- pyyaml (config files)
- jupyter (notebooks)
- pytest (testing)

## Version History

### v0.1.0 (Initial Implementation)
- Core ABM with WT, DIP, IFN
- Parameter sweep capabilities
- Metrics: NWTrel, NWTNorm
- Plotting for paper figures
- CLI and Python API
- HDF5/pickle I/O
- Example notebooks
- Basic tests

### Future Versions
- v0.2.0: Optimization (Numba/Cython)
- v0.3.0: Additional biological features
- v1.0.0: Full validation against experimental data

## Citation

When using this code, please cite:
1. The original DIP-IFN paper [citation TBD]
2. This implementation [DOI/GitHub TBD]

## Contributing

To contribute:
1. Fork repository
2. Create feature branch
3. Add tests
4. Submit pull request

## Contact

For questions, issues, or collaborations:
- [Contact information TBD]
- GitHub Issues: [URL TBD]

