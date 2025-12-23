# DIP-IFN GUI User Guide

## Overview

The DIP-IFN Agent-Based Model now includes a comprehensive **Graphical User Interface (GUI)** that makes it easy to configure, run, visualize, and save simulations without writing code.

![GUI Screenshot](gui_screenshot.png)

## Launching the GUI

### Method 1: Direct Script
```bash
source venv/bin/activate
python run_gui.py
```

### Method 2: From Python
```python
from dip_ifn_abm import launch_gui
launch_gui()
```

### Method 3: Module
```bash
python -m dip_ifn_abm.gui
```

## GUI Layout

The interface is divided into two main panels:

### Left Panel - Controls & Parameters
- **Parameter Configuration**: All simulation parameters
- **Control Buttons**: Run, save, load functions
- **Status Log**: Real-time feedback and results

### Right Panel - Visualization
- **Plot Type Selector**: Choose what to visualize
- **Interactive Plot**: Matplotlib canvas with zoom/pan
- **Navigation Toolbar**: Save, zoom, pan controls

---

## Parameter Sections

### 1. Reproduction Fitness

**WT Fitness (rfWT)**
- Range: 4-40
- Default: 16.0
- Description: Number of WT viruses produced per agent per lysis
- Paper values: 4, 8, 12, 16, 20, 24, 28, 32, 36, 40

**DIP Fitness (rfDIP)**
- Range: 4-40
- Default: 20.0
- Description: Number of DIPs produced per agent per lysis
- Higher values = more aggressive DIP replication

### 2. Interferon Parameters

**IFN Strength**
- Options: 0, 1, 250, 500
- Default: 0 (no interferon)
- **0**: No interferon protection
- **1**: Very strong protection (most cells protected)
- **250**: Medium protection
- **500**: Weak protection

### 3. Initial Conditions

**Initial WT Count**
- Default: 10
- Description: Number of WT viruses per cell in initial 3×3 infection region

**Initial DIP Count**
- Default: 100
- Description: Number of DIPs per cell in initial infection region

**WT/DIP Ratio**
- Automatically calculated and displayed
- Paper uses: 0.01, 0.1, 1.0

### 4. Simulation Settings

**Grid Size**
- Options: 100, 200, 500, 1000
- Default: 200
- Description: Size of 2D lattice (N×N)
- **100**: Fast prototyping (~1-2 min)
- **200**: Quick simulations (~2-5 min)
- **500**: Detailed dynamics (~5-15 min)
- **1000**: Paper standard (~10-30 min)

**Time (hours)**
- Default: 360 (15 days)
- Description: Total simulation duration
- Common values: 100, 200, 360

**Replicates**
- Range: 1-20
- Default: 5
- Description: Number of stochastic replicates
- More replicates = better statistics but slower

**Random Seed**
- Optional
- Default: 42
- Description: For reproducible results
- Leave blank for random seed

---

## Running Simulations

### Step-by-Step

1. **Configure Parameters**
   - Adjust sliders and input boxes as desired
   - Watch the WT/DIP ratio update automatically

2. **Click "▶ Run Simulation"**
   - Button changes to "⏳ Running..."
   - Progress bar animates
   - Status log shows progress

3. **View Results**
   - Plot automatically updates when complete
   - Status log shows summary statistics
   - Use plot type selector to switch views

### Example Workflows

#### Quick Test
```
Grid Size: 100
Time: 50 hours
Replicates: 3
→ Result in ~1 minute
```

#### Standard Run
```
Grid Size: 200
Time: 360 hours
Replicates: 5
→ Result in ~5 minutes
```

#### Publication Quality
```
Grid Size: 1000
Time: 360 hours
Replicates: 10
→ Result in ~30 minutes
```

---

## Visualization Options

### Plot Type: Viral Load
- Shows WT and DIP counts over time
- Log scale on y-axis
- Shaded regions show ± standard deviation
- Blue = WT, Orange = DIP

### Plot Type: NWTrel
- Shows relative WT population
- NWTrel = (WT - DIP) / (WT + DIP)
- NWTrel > 0: WT dominates
- NWTrel < 0: DIP dominates
- Black dashed line at 0

### Plot Type: Both
- Two panels showing both visualizations
- Useful for comprehensive analysis

### Interactive Controls
- **Pan**: Click and drag
- **Zoom**: Use mouse wheel or zoom button
- **Reset**: Home button in toolbar
- **Save**: Floppy disk icon in toolbar

---

## Saving Results

### Save Data 💾
Saves simulation data to file.

**Formats:**
- **HDF5 (.h5)**: Compressed, efficient, recommended
- **CSV (.csv)**: Human-readable, for external analysis

**Contents:**
- All time series data (WT, DIP for each replicate)
- Configuration parameters
- Spatial snapshots (if enabled)

**Usage:**
1. Click "💾 Save Data"
2. Choose format and location
3. File is saved with metadata

### Save Plot 📊
Saves current visualization to image file.

**Formats:**
- **PNG (.png)**: High quality, web-friendly
- **PDF (.pdf)**: Vector, publication quality
- **SVG (.svg)**: Vector, editable

**Settings:**
- Resolution: 300 DPI (publication quality)
- Includes all current plot settings

**Usage:**
1. Configure plot type as desired
2. Click "📊 Save Plot"
3. Choose format and location

### Save Config 💾
Saves current parameter configuration.

**Format:** JSON (.json)

**Contents:**
- All parameter values
- Grid size, time, replicates
- Random seed

**Usage:**
1. Configure parameters
2. Click "💾 Save Config"
3. File can be loaded later

### Load Config 📋
Loads previously saved configuration.

**Usage:**
1. Click "📋 Load Config"
2. Select JSON file
3. All parameters are updated

---

## Tips & Best Practices

### Performance Optimization

**For Quick Tests:**
- Grid Size: 100-200
- Time: 50-100 hours
- Replicates: 3-5

**For Reliable Results:**
- Grid Size: 500-1000
- Time: 200-360 hours
- Replicates: 10+

### Parameter Selection

**Reproduce Paper Conditions:**
- rfWT: 16, rfDIP: 20
- Initial WT/DIP: 10/100 (ratio = 0.1)
- Grid: 1000, Time: 360h
- IFN: 0 (baseline) or 1 (strong)

**Explore IFN Effects:**
1. Run with IFN = 0 (save config)
2. Change to IFN = 1
3. Run again
4. Compare results

**Test DIP Dominance:**
- Set rfDIP > rfWT
- Watch NWTrel plot
- Lower rfWT/rfDIP ratio delays WT takeover

### Workflow Recommendations

1. **Start Small**: Test with grid=100, time=50
2. **Verify**: Check that results make sense
3. **Scale Up**: Increase to production parameters
4. **Replicate**: Run multiple times with different seeds
5. **Document**: Save configs and plots

---

## Interpreting Results

### Status Log

**Key Statistics:**
- **Peak WT**: Maximum WT viral load reached
- **Peak DIP**: Maximum DIP viral load reached
- Reported as mean across replicates

**Example Output:**
```
[14:32:15] Starting simulation with 5 replicates...
[14:32:15] Grid: 200×200, Time: 100h
[14:32:15] rfWT=16.0, rfDIP=20.0, IFN=0.0
[14:34:22] ✓ Simulation complete!
[14:34:22]   Peak WT: 62,333
[14:34:22]   Peak DIP: 6,199
```

### Viral Load Plot

**What to Look For:**
- **Initial growth**: Both WT and DIP increase
- **DIP peak**: Usually occurs first
- **WT takeover**: WT eventually dominates (if rfWT high enough)
- **Final state**: One or both populations may decline

**Typical Patterns:**
- **High rfWT**: Fast WT takeover
- **High rfDIP**: Prolonged DIP dominance
- **Strong IFN**: Reduced peak loads, slower spread
- **Weak IFN**: Minimal effect

### NWTrel Plot

**Interpretation:**
- **Negative → Positive**: WT overtaking DIP
- **Crossing time**: Time when WT > DIP
- **Final value**: 
  - Close to +1: WT dominant
  - Close to -1: DIP dominant
  - Near 0: Balanced coexistence

---

## Troubleshooting

### GUI Won't Launch

**Problem:** `No module named 'tkinter'`

**Solution:**
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS (should be included)
# Windows (should be included)
```

### Simulation Too Slow

**Solutions:**
1. Reduce grid size (1000 → 200)
2. Reduce time (360 → 100)
3. Reduce replicates (10 → 3)
4. Close other applications

### Out of Memory

**Solutions:**
1. Reduce grid size
2. Close other applications
3. Don't save spatial snapshots
4. Run fewer replicates simultaneously

### Invalid Parameters Error

**Check:**
- All fields contain valid numbers
- Fitness values are non-negative
- Grid size is reasonable (10-1000)
- Replicates between 1-100

### Plot Not Updating

**Try:**
1. Change plot type to force refresh
2. Run simulation again
3. Clear results and retry

---

## Keyboard Shortcuts

### Matplotlib Toolbar
- **Home**: Reset view
- **Back**: Previous view
- **Forward**: Next view
- **Pan**: Click and drag to pan
- **Zoom**: Rectangle zoom
- **Configure**: Adjust subplot margins
- **Save**: Save figure

---

## Advanced Features

### Background Execution

Simulations run in a background thread, so the GUI remains responsive. You can:
- Monitor progress in real-time
- View status log updates
- Cancel is not yet implemented (close window to stop)

### Configuration Management

**Save Templates:**
1. Configure common parameter sets
2. Save as JSON files
3. Load quickly for different experiments

**Example Files:**
- `config_baseline.json` - Standard conditions
- `config_strong_ifn.json` - Strong IFN
- `config_high_dip.json` - DIP-dominant scenario

---

## Comparing Conditions

### Manual Comparison

1. Run first condition
2. Save plot as `condition1.png`
3. Change parameters
4. Run second condition
5. Save plot as `condition2.png`
6. Compare externally

### Data Comparison

1. Run condition 1, save data as `cond1.h5`
2. Run condition 2, save data as `cond2.h5`
3. Use Python API to load and compare:

```python
from dip_ifn_abm.io import load_results_hdf5
from dip_ifn_abm.metrics import aggregate_replicates
import matplotlib.pyplot as plt

r1 = load_results_hdf5('cond1.h5')
r2 = load_results_hdf5('cond2.h5')

s1 = aggregate_replicates(r1)
s2 = aggregate_replicates(r2)

plt.plot(s1['time'], s1['WT_mean'], label='Condition 1')
plt.plot(s2['time'], s2['WT_mean'], label='Condition 2')
plt.legend()
plt.show()
```

---

## FAQ

**Q: Can I run multiple simulations in parallel?**
A: Launch multiple GUI windows (run `python run_gui.py` multiple times).

**Q: How do I reproduce paper figures?**
A: Use the paper parameters (rfWT=16, rfDIP=20, grid=1000, etc.). For sweeps, use the Python API.

**Q: Can I pause/resume simulations?**
A: Not currently. Plan simulation time accordingly.

**Q: What format should I use for data?**
A: HDF5 (.h5) for efficiency and Python compatibility. CSV for external tools like Excel or R.

**Q: How accurate are the results?**
A: Stochastic model - use multiple replicates (5-10+) for reliable statistics.

**Q: Can I export animations?**
A: Not directly in GUI. Use Python API with spatial snapshots and create animations manually.

---

## Support

For issues, questions, or feature requests:
- Check README.md and QUICKSTART.md
- Review example notebooks
- Check implementation notes
- Report bugs to development team

---

## Version History

### v1.0 (Current)
- Full parameter configuration
- Real-time visualization
- Multiple plot types
- Save/load functionality
- Background execution
- Status logging

### Planned Features
- Pause/resume simulations
- Side-by-side comparison
- Parameter sweep GUI
- Animation export
- Custom color schemes
- Plot templates

---

**Enjoy exploring DIP-IFN dynamics with the GUI!** 🧬🦠

