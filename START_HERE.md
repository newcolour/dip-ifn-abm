# 🚀 START HERE - DIP-IFN Agent-Based Model

## ⚡ Quick Start (30 seconds)

### Launch the GUI (Easiest!)

```bash
cd /home/simone-bianco/Work/Sara
source venv/bin/activate
python run_gui.py
```

**That's it!** The GUI will open with:
- ✅ All parameters ready to configure
- ✅ Interactive visualization
- ✅ One-click simulation runs
- ✅ Save data and plots instantly

---

## 📚 What to Read Next

### For GUI Users
1. **README_GUI.md** (2 min read) - Quick GUI reference
2. **GUI_GUIDE.md** (10 min read) - Complete GUI tutorial

### For Programmers
1. **QUICKSTART.md** (5 min read) - Python API & CLI
2. **README.md** (15 min read) - Full documentation

### For Developers
1. **IMPLEMENTATION_NOTES.md** - Technical details
2. **PACKAGE_SUMMARY.md** - Code structure

---

## 🎯 Three Ways to Use

### 1️⃣ GUI (No Coding!)
```bash
python run_gui.py
```
**Best for:** Quick tests, exploration, presentations

### 2️⃣ Python API
```python
from dip_ifn_abm import SimulationConfig, run_replicates
config = SimulationConfig(rfWT=16, rfDIP=20)
results = run_replicates(config, n_reps=10)
```
**Best for:** Custom analysis, scripts, automation

### 3️⃣ Command Line
```bash
python -m dip_ifn_abm.cli run --rfWT 16 --rfDIP 20 --output sim.h5
```
**Best for:** Batch jobs, HPC, reproducible workflows

---

## ✅ Verify Installation

```bash
# Test the framework
python tests/test_basic_dynamics.py

# Expected output:
# ✓ Config validation test passed
# ✓ Periodic boundary conditions test passed
# ✓ DIP dependency test passed
# ✓ Reproduction test passed
# ✓ IFN protection test passed
# ✅ All tests passed!
```

---

## 🎮 Try a Quick Demo

```bash
# 2-minute demo
python demo_run.py

# Comprehensive demo (5 minutes)
python comprehensive_demo.py
```

---

## 📖 Documentation Map

| File | What It Is | Read Time |
|------|-----------|-----------|
| **START_HERE.md** | This file! | 1 min |
| **README_GUI.md** | GUI quick ref | 2 min |
| **GUI_GUIDE.md** | Complete GUI manual | 10 min |
| **QUICKSTART.md** | API & CLI guide | 5 min |
| **README.md** | Full documentation | 15 min |
| **GUI_FEATURES.md** | GUI feature list | 5 min |
| **IMPLEMENTATION_NOTES.md** | Technical details | 20 min |
| **PACKAGE_SUMMARY.md** | Implementation status | 10 min |
| **FINAL_SUMMARY.md** | Project completion | 10 min |

---

## 🎓 Learning Path

### Beginner (GUI User)
```
1. Launch GUI → python run_gui.py
2. Read README_GUI.md
3. Run default simulation
4. Try different parameters
5. Save your results
```

### Intermediate (Python User)
```
1. Read QUICKSTART.md
2. Try demo_run.py
3. Open notebooks/01_basic_simulation.ipynb
4. Write your own scripts
5. Run parameter sweeps
```

### Advanced (Developer)
```
1. Read IMPLEMENTATION_NOTES.md
2. Review source code in dip_ifn_abm/
3. Run comprehensive_demo.py
4. Extend the framework
5. Contribute improvements
```

---

## 🆘 Common Issues

### GUI won't launch
```bash
# Install tkinter
sudo apt-get install python3-tk  # Ubuntu/Debian
```

### Module not found
```bash
# Make sure you're in the venv
source venv/bin/activate

# Reinstall if needed
pip install -e .
```

### Simulation too slow
```
In GUI:
- Reduce Grid Size (1000 → 200)
- Reduce Time (360 → 100)
- Reduce Replicates (10 → 3)
```

---

## 💡 Quick Tips

### For Fast Results
- Grid: 100-200
- Time: 50-100 hours
- Reps: 3-5
- **Result:** 1-5 minutes

### For Publication Quality
- Grid: 1000
- Time: 360 hours
- Reps: 10+
- **Result:** 20-40 minutes

### Key Parameters
- **rfWT**: WT reproduction (4-40)
- **rfDIP**: DIP reproduction (4-40)
- **IFNst**: Interferon (0/1/250/500)
- **Initial ratio**: WT/DIP (0.01/0.1/1.0)

---

## 🎯 What You Can Do

✅ Run single simulations with replicates
✅ Compare IFN conditions  
✅ Test different fitness values  
✅ Analyze WT-DIP dynamics  
✅ Generate publication figures  
✅ Export data (HDF5, CSV)  
✅ Save high-quality plots  
✅ Run parameter sweeps  
✅ Reproduce paper results  

---

## 📦 Package Contents

```
/home/simone-bianco/Work/Sara/
├── run_gui.py              ← Launch GUI here! ⭐
├── demo_run.py             ← Quick demo
├── comprehensive_demo.py   ← Full demo
├── dip_ifn_abm/           ← Source code
│   ├── gui.py             ← GUI implementation ⭐
│   ├── simulation.py      ← Core engine
│   ├── plotting.py        ← Visualization
│   └── notebooks/         ← Tutorials
├── tests/                 ← Unit tests
├── venv/                  ← Virtual environment
└── *.md                   ← Documentation
```

---

## 🎉 You're Ready!

The framework is **fully operational** with:
- ✅ Complete simulation engine
- ✅ Comprehensive GUI ⭐
- ✅ All tests passing
- ✅ Full documentation
- ✅ Example workflows

**Start exploring DIP-IFN dynamics now!**

```bash
python run_gui.py
```

---

## 📞 Need Help?

1. **GUI issues** → See GUI_GUIDE.md troubleshooting
2. **API questions** → Check QUICKSTART.md
3. **Examples** → Try demo_run.py
4. **Technical** → Read IMPLEMENTATION_NOTES.md

---

**Happy Modeling!** 🧬🦠✨

*Last updated: December 22, 2024*

