# GUI Quick Reference

## Launch GUI

```bash
# From terminal
source venv/bin/activate
python run_gui.py

# Or from Python
python -c "from dip_ifn_abm import launch_gui; launch_gui()"
```

## Quick Start

1. **Set Parameters** (left panel)
   - Reproduction fitness: rfWT, rfDIP
   - Interferon: 0 (none), 1 (strong), 250, 500
   - Initial conditions: WT count, DIP count
   - Grid size, time, replicates

2. **Run Simulation**
   - Click "▶ Run Simulation"
   - Watch status log for progress
   - Wait for completion

3. **View Results**
   - Choose plot type (Viral Load / NWTrel / Both)
   - Use toolbar to zoom/pan
   - Read statistics in status log

4. **Save Results**
   - 💾 Save Data → HDF5 or CSV
   - 📊 Save Plot → PNG, PDF, or SVG
   - 💾 Save Config → JSON for later use

## Key Features

✅ **All Simulation Parameters** - Complete control over model  
✅ **Real-time Visualization** - Matplotlib plots with interaction  
✅ **Multiple Plot Types** - Viral load, NWTrel, combined  
✅ **Save Everything** - Data, plots, configurations  
✅ **Load Configurations** - Reuse parameter sets  
✅ **Background Execution** - Responsive UI during runs  
✅ **Status Logging** - See what's happening  
✅ **Parameter Validation** - Prevents invalid inputs  

## Recommended Settings

### Quick Test (1-2 min)
```
Grid: 100
Time: 50 hours
Replicates: 3
```

### Standard Run (5-10 min)
```
Grid: 200
Time: 360 hours
Replicates: 5
```

### Publication Quality (20-40 min)
```
Grid: 1000
Time: 360 hours
Replicates: 10
```

## Tips

- **Start small** - Test with grid=100 first
- **Use log** - Status log shows real-time progress
- **Save configs** - Reuse successful parameter sets
- **Multiple replicates** - Improves statistical reliability
- **Watch ratio** - WT/DIP ratio updates automatically

## Full Documentation

See **GUI_GUIDE.md** for complete documentation including:
- Detailed parameter descriptions
- Interpretation guidelines
- Troubleshooting
- Advanced features
- FAQ

---

*Part of the DIP-IFN Agent-Based Model package*

