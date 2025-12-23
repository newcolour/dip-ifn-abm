# DIP-IFN GUI - Feature Overview

## 🎨 Interface Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│  DIP-IFN Agent-Based Model - Simulation GUI                         │
├──────────────────┬──────────────────────────────────────────────────┤
│                  │                                                   │
│  PARAMETERS      │         VISUALIZATION AREA                       │
│  ============    │                                                   │
│                  │    Plot Type: ○ Viral Load  ○ NWTrel  ○ Both    │
│  Reproduction    │    ┌──────────────────────────────────────────┐  │
│  Fitness         │    │                                          │  │
│  ┌────────────┐  │    │                                          │  │
│  │ rfWT: 16.0 │  │    │         [Interactive Plot]               │  │
│  │ rfDIP: 20.0│  │    │                                          │  │
│  └────────────┘  │    │      - Zoom/Pan with mouse               │  │
│                  │    │      - Navigation toolbar                │  │
│  Interferon      │    │      - Real-time updates                 │  │
│  ┌────────────┐  │    │                                          │  │
│  │ IFN: [0]▼  │  │    │                                          │  │
│  └────────────┘  │    └──────────────────────────────────────────┘  │
│                  │                                                   │
│  Initial         │    [Matplotlib Navigation Toolbar]               │
│  Conditions      │    🏠 ◀ ▶ 🔍 📏 💾                                │
│  ┌────────────┐  │                                                   │
│  │ WT:  10    │  │                                                   │
│  │ DIP: 100   │  │                                                   │
│  │ Ratio: 0.1 │  │                                                   │
│  └────────────┘  │                                                   │
│                  │                                                   │
│  Simulation      │                                                   │
│  Settings        │                                                   │
│  ┌────────────┐  │                                                   │
│  │ Grid: 200  │  │                                                   │
│  │ Time: 360h │  │                                                   │
│  │ Reps: 5    │  │                                                   │
│  │ Seed: 42   │  │                                                   │
│  └────────────┘  │                                                   │
│                  │                                                   │
│  ┌────────────┐  │                                                   │
│  │ ▶ RUN      │  │                                                   │
│  │ SIMULATION │  │                                                   │
│  └────────────┘  │                                                   │
│                  │                                                   │
│  ┌──────┬─────┐  │                                                   │
│  │ 💾   │ 📊  │  │                                                   │
│  │ Save │ Save│  │                                                   │
│  │ Data │ Plot│  │                                                   │
│  └──────┴─────┘  │                                                   │
│                  │                                                   │
│  ┌──────┬─────┐  │                                                   │
│  │ 📋   │ 💾  │  │                                                   │
│  │ Load │ Save│  │                                                   │
│  │ Cfg  │ Cfg │  │                                                   │
│  └──────┴─────┘  │                                                   │
│                  │                                                   │
│  Status Log      │                                                   │
│  ┌────────────┐  │                                                   │
│  │[14:32:15]  │  │                                                   │
│  │Starting... │  │                                                   │
│  │[14:34:22]  │  │                                                   │
│  │✓ Complete! │  │                                                   │
│  │Peak WT:    │  │                                                   │
│  │  62,333    │  │                                                   │
│  └────────────┘  │                                                   │
│  [Progress Bar]  │                                                   │
│                  │                                                   │
└──────────────────┴──────────────────────────────────────────────────┘
```

## 📋 Parameter Controls

### Reproduction Fitness Section
```
┌─────────────────────────────────┐
│  Reproduction Fitness           │
├─────────────────────────────────┤
│  WT Fitness (rfWT):    [16.0  ] │ Range: 4-40
│  DIP Fitness (rfDIP):  [20.0  ] │ Range: 4-40
└─────────────────────────────────┘
```

### Interferon Parameters Section
```
┌─────────────────────────────────┐
│  Interferon Parameters          │
├─────────────────────────────────┤
│  IFN Strength:  [0      ▼]      │
│                                  │
│  0=None, 1=Strong               │
│  250=Medium, 500=Weak           │
└─────────────────────────────────┘
```

### Initial Conditions Section
```
┌─────────────────────────────────┐
│  Initial Conditions             │
├─────────────────────────────────┤
│  Initial WT count:   [10      ] │
│  Initial DIP count:  [100     ] │
│  WT/DIP Ratio:       0.100      │
└─────────────────────────────────┘
```

### Simulation Settings Section
```
┌─────────────────────────────────┐
│  Simulation Settings            │
├─────────────────────────────────┤
│  Grid Size:     [200    ▼]      │ pixels
│  Time (hours):  [360      ]      │ (15 days = 360h)
│  Replicates:    [5        ]      │ (1-20)
│  Random Seed:   [42       ]      │ (optional)
└─────────────────────────────────┘
```

## 🎮 Control Buttons

### Main Actions
```
┌─────────────────────────────────┐
│  ▶ Run Simulation               │  ← Large, prominent
└─────────────────────────────────┘

┌──────────────────┬──────────────┐
│  💾 Save Data    │  📊 Save Plot│
└──────────────────┴──────────────┘

┌──────────────────┬──────────────┐
│  📋 Load Config  │  💾 Save Cfg │
└──────────────────┴──────────────┘

┌─────────────────────────────────┐
│  🗑️ Clear Results               │
└─────────────────────────────────┘
```

## 📊 Visualization Options

### Plot Type Selector (Radio Buttons)
```
Plot Type:  ○ Viral Load    ○ NWTrel    ○ Both
```

### Plot Types

**1. Viral Load**
- Shows WT (blue) and DIP (orange) over time
- Log scale y-axis
- Shaded error regions (± std dev)
- Legend and grid

**2. NWTrel**
- Shows (WT - DIP) / (WT + DIP)
- Horizontal line at 0
- Indicates WT dominance (>0) or DIP dominance (<0)

**3. Both**
- Two panels stacked vertically
- Viral Load on top
- NWTrel on bottom

### Interactive Features
- **Zoom**: Mouse wheel or zoom button
- **Pan**: Click and drag
- **Reset**: Home button
- **Save**: Built-in save button
- **Configure**: Adjust margins

## 📝 Status Log

### Real-time Updates
```
┌──────────────────────────────────┐
│  Status Log                      │
├──────────────────────────────────┤
│  [14:32:15] Ready. Configure...  │
│  [14:32:20] Starting simulation  │
│  [14:32:20] Grid: 200×200        │
│  [14:32:20] rfWT=16, rfDIP=20    │
│  [14:34:22] ✓ Simulation done!   │
│  [14:34:22]   Peak WT: 62,333    │
│  [14:34:22]   Peak DIP: 6,199    │
│                                   │
│  [████████████████░░░░] Running  │
└──────────────────────────────────┘
```

## 💾 Save Dialogs

### Save Data
```
File formats:
  • HDF5 files (*.h5)     ← Recommended
  • CSV files (*.csv)
  • All files (*.*)
```

### Save Plot
```
File formats:
  • PNG files (*.png)     ← High quality
  • PDF files (*.pdf)     ← Publication
  • SVG files (*.svg)     ← Vector
  • All files (*.*)
```

### Save/Load Config
```
File format:
  • JSON files (*.json)
  • All files (*.*)
```

## 🎯 Workflow Example

### Typical Usage Flow

```
1. Launch GUI
   └─> python run_gui.py

2. Configure Parameters
   ├─> Set rfWT = 16
   ├─> Set rfDIP = 20
   ├─> Set IFN = 0
   ├─> Set Grid = 200
   └─> Set Reps = 5

3. Run Simulation
   └─> Click "▶ Run Simulation"
       ├─> Watch status log
       ├─> See progress bar
       └─> Wait for completion

4. View Results
   ├─> Automatic plot display
   ├─> Check statistics in log
   └─> Switch plot types

5. Save Everything
   ├─> Save Data (HDF5)
   ├─> Save Plot (PNG)
   └─> Save Config (JSON)

6. Try New Parameters
   ├─> Modify values
   ├─> Run again
   └─> Compare results
```

## 🚀 Quick Actions

### Presets (Manual)

**Quick Test**
```
Grid: 100
Time: 50
Reps: 3
→ ~1 minute
```

**Standard**
```
Grid: 200
Time: 360
Reps: 5
→ ~5 minutes
```

**Publication**
```
Grid: 1000
Time: 360
Reps: 10
→ ~30 minutes
```

## 🎨 Visual Features

### Color Scheme
- **WT**: Blue (#1f77b4)
- **DIP**: Orange (#ff7f0e)
- **NWTrel**: Dark Blue
- **Background**: Light gray
- **Grid**: Light alpha

### Fonts
- **Title**: Arial 12pt Bold
- **Labels**: Arial 10-11pt
- **Status**: Courier 9pt (monospace)

### Layout
- **Left Panel**: ~30% width
- **Right Panel**: ~70% width
- **Resizable**: Drag divider
- **Scrollable**: Left panel scrolls

## ⚡ Performance

### Responsiveness
- Background threading
- Non-blocking UI
- Real-time updates
- Smooth animations

### Memory
- Efficient data structures
- Garbage collection
- No memory leaks
- Handles large grids

## 🔧 Technical Details

### Built With
- **tkinter**: GUI framework
- **matplotlib**: Plotting (TkAgg backend)
- **threading**: Background execution
- **numpy**: Data processing

### Features
- Thread-safe updates
- Error handling
- Input validation
- Auto-save prompts
- Keyboard shortcuts (matplotlib)

---

**The GUI makes DIP-IFN simulations accessible to everyone!** 🎉

No coding required - just point, click, and explore viral dynamics!

