"""
Graphical User Interface for DIP-IFN Agent-Based Model.

A comprehensive GUI for running simulations, visualizing results, and saving data.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import json
from pathlib import Path
from datetime import datetime

from .config import SimulationConfig
from .simulation import run_replicates
from .metrics import aggregate_replicates, compute_NWTrel
from .io import save_results_hdf5, export_timeseries_csv


class DIPIFNGUI:
    """
    Main GUI application for DIP-IFN simulations.
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("DIP-IFN Agent-Based Model - Simulation GUI")
        self.root.geometry("1400x900")
        
        # Simulation state
        self.results = None
        self.is_running = False
        self.current_config = None
        
        # Setup GUI
        self._setup_styles()
        self._create_widgets()
        self._load_default_values()
        
    def _setup_styles(self):
        """Configure ttk styles."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Section.TLabel', font=('Arial', 10, 'bold'))
        style.configure('Run.TButton', font=('Arial', 10, 'bold'), padding=10)
        
    def _create_widgets(self):
        """Create all GUI widgets."""
        # Main container
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Parameters and controls
        left_panel = ttk.Frame(main_container)
        main_container.add(left_panel, weight=1)
        
        # Right panel - Visualization
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=3)
        
        # Build panels
        self._create_left_panel(left_panel)
        self._create_right_panel(right_panel)
        
    def _create_left_panel(self, parent):
        """Create left panel with parameters and controls."""
        # Add scrollbar
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Title
        title = ttk.Label(scrollable_frame, text="Simulation Parameters", style='Title.TLabel')
        title.pack(pady=10, padx=10, anchor='w')
        
        # Parameter sections
        self._create_reproduction_params(scrollable_frame)
        self._create_ifn_params(scrollable_frame)
        self._create_initial_conditions(scrollable_frame)
        self._create_simulation_params(scrollable_frame)
        self._create_control_buttons(scrollable_frame)
        self._create_status_display(scrollable_frame)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def _create_reproduction_params(self, parent):
        """Create reproduction fitness parameter section."""
        frame = ttk.LabelFrame(parent, text="Reproduction Fitness", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # rfWT
        ttk.Label(frame, text="WT Fitness (rfWT):").grid(row=0, column=0, sticky='w', pady=2)
        self.rfWT_var = tk.StringVar(value="16.0")
        ttk.Entry(frame, textvariable=self.rfWT_var, width=15).grid(row=0, column=1, pady=2)
        ttk.Label(frame, text="Range: 4-40", font=('Arial', 8)).grid(row=0, column=2, sticky='w', padx=5)
        
        # rfDIP
        ttk.Label(frame, text="DIP Fitness (rfDIP):").grid(row=1, column=0, sticky='w', pady=2)
        self.rfDIP_var = tk.StringVar(value="20.0")
        ttk.Entry(frame, textvariable=self.rfDIP_var, width=15).grid(row=1, column=1, pady=2)
        ttk.Label(frame, text="Range: 4-40", font=('Arial', 8)).grid(row=1, column=2, sticky='w', padx=5)
        
    def _create_ifn_params(self, parent):
        """Create interferon parameter section."""
        frame = ttk.LabelFrame(parent, text="Interferon Parameters", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # IFN strength
        ttk.Label(frame, text="IFN Strength:").grid(row=0, column=0, sticky='w', pady=2)
        self.IFNst_var = tk.StringVar(value="0")
        ifn_combo = ttk.Combobox(frame, textvariable=self.IFNst_var, width=12, state='readonly')
        ifn_combo['values'] = ('0', '1', '250', '500')
        ifn_combo.grid(row=0, column=1, pady=2)
        
        ttk.Label(frame, text="0=None, 1=Strong", font=('Arial', 8)).grid(row=1, column=0, columnspan=2, sticky='w')
        ttk.Label(frame, text="250=Medium, 500=Weak", font=('Arial', 8)).grid(row=2, column=0, columnspan=2, sticky='w')
        
    def _create_initial_conditions(self, parent):
        """Create initial conditions section."""
        frame = ttk.LabelFrame(parent, text="Initial Conditions", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Initial WT
        ttk.Label(frame, text="Initial WT count:").grid(row=0, column=0, sticky='w', pady=2)
        self.init_WT_var = tk.StringVar(value="10")
        ttk.Entry(frame, textvariable=self.init_WT_var, width=15).grid(row=0, column=1, pady=2)
        
        # Initial DIP
        ttk.Label(frame, text="Initial DIP count:").grid(row=1, column=0, sticky='w', pady=2)
        self.init_DIP_var = tk.StringVar(value="100")
        ttk.Entry(frame, textvariable=self.init_DIP_var, width=15).grid(row=1, column=1, pady=2)
        
        # Ratio display
        ttk.Label(frame, text="WT/DIP Ratio:", font=('Arial', 9, 'bold')).grid(row=2, column=0, sticky='w', pady=5)
        self.ratio_label = ttk.Label(frame, text="0.10", font=('Arial', 9))
        self.ratio_label.grid(row=2, column=1, sticky='w', pady=5)
        
        # Update ratio on change
        self.init_WT_var.trace('w', self._update_ratio)
        self.init_DIP_var.trace('w', self._update_ratio)
        
    def _create_simulation_params(self, parent):
        """Create simulation parameter section."""
        frame = ttk.LabelFrame(parent, text="Simulation Settings", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Grid size
        ttk.Label(frame, text="Grid Size:").grid(row=0, column=0, sticky='w', pady=2)
        self.grid_size_var = tk.StringVar(value="200")
        grid_combo = ttk.Combobox(frame, textvariable=self.grid_size_var, width=12)
        grid_combo['values'] = ('100', '200', '500', '1000')
        grid_combo.grid(row=0, column=1, pady=2)
        ttk.Label(frame, text="pixels", font=('Arial', 8)).grid(row=0, column=2, sticky='w', padx=5)
        
        # Simulation time
        ttk.Label(frame, text="Time (hours):").grid(row=1, column=0, sticky='w', pady=2)
        self.time_var = tk.StringVar(value="360")
        ttk.Entry(frame, textvariable=self.time_var, width=15).grid(row=1, column=1, pady=2)
        ttk.Label(frame, text="(15 days = 360h)", font=('Arial', 8)).grid(row=1, column=2, sticky='w', padx=5)
        
        # Replicates
        ttk.Label(frame, text="Replicates:").grid(row=2, column=0, sticky='w', pady=2)
        self.reps_var = tk.StringVar(value="5")
        ttk.Entry(frame, textvariable=self.reps_var, width=15).grid(row=2, column=1, pady=2)
        ttk.Label(frame, text="(1-20)", font=('Arial', 8)).grid(row=2, column=2, sticky='w', padx=5)
        
        # Random seed
        ttk.Label(frame, text="Random Seed:").grid(row=3, column=0, sticky='w', pady=2)
        self.seed_var = tk.StringVar(value="42")
        ttk.Entry(frame, textvariable=self.seed_var, width=15).grid(row=3, column=1, pady=2)
        ttk.Label(frame, text="(optional)", font=('Arial', 8)).grid(row=3, column=2, sticky='w', padx=5)
        
    def _create_control_buttons(self, parent):
        """Create control buttons."""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Run button
        self.run_button = ttk.Button(
            frame,
            text="▶ Run Simulation",
            command=self._run_simulation,
            style='Run.TButton'
        )
        self.run_button.pack(fill=tk.X, pady=5)
        
        # Button frame for other controls
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        # Save buttons
        ttk.Button(
            button_frame,
            text="💾 Save Data",
            command=self._save_data
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        ttk.Button(
            button_frame,
            text="📊 Save Plot",
            command=self._save_plot
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        # Action buttons
        button_frame2 = ttk.Frame(frame)
        button_frame2.pack(fill=tk.X, pady=5)
        
        ttk.Button(
            button_frame2,
            text="📋 Load Config",
            command=self._load_config
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        ttk.Button(
            button_frame2,
            text="💾 Save Config",
            command=self._save_config
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        
        # Clear button
        ttk.Button(
            frame,
            text="🗑️ Clear Results",
            command=self._clear_results
        ).pack(fill=tk.X, pady=5)
        
    def _create_status_display(self, parent):
        """Create status display area."""
        frame = ttk.LabelFrame(parent, text="Status Log", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.status_text = scrolledtext.ScrolledText(
            frame,
            height=8,
            width=35,
            wrap=tk.WORD,
            font=('Courier', 9)
        )
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # Progress bar
        self.progress = ttk.Progressbar(frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)
        
    def _create_right_panel(self, parent):
        """Create right panel with visualization."""
        # Top: Plot type selector
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(control_frame, text="Plot Type:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.plot_type_var = tk.StringVar(value="viral_load")
        
        plot_types = [
            ("Viral Load", "viral_load"),
            ("NWTrel", "nwtrel"),
            ("Both", "both"),
        ]
        
        for text, value in plot_types:
            ttk.Radiobutton(
                control_frame,
                text=text,
                variable=self.plot_type_var,
                value=value,
                command=self._update_plot
            ).pack(side=tk.LEFT, padx=5)
        
        # Middle: Matplotlib canvas
        self.fig = Figure(figsize=(10, 8), dpi=100)
        
        canvas_frame = ttk.Frame(parent)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=canvas_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Navigation toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, canvas_frame)
        toolbar.update()
        
        # Initial plot
        self._show_welcome_plot()
        
    def _show_welcome_plot(self):
        """Show welcome message on plot area."""
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.text(
            0.5, 0.5,
            "DIP-IFN Agent-Based Model\n\n" +
            "Configure parameters and click\n" +
            "'Run Simulation' to begin",
            ha='center', va='center',
            fontsize=16,
            transform=ax.transAxes
        )
        ax.axis('off')
        self.canvas.draw()
        
    def _load_default_values(self):
        """Load default parameter values."""
        self._log("Ready. Configure parameters and run simulation.")
        self._update_ratio()
        
    def _update_ratio(self, *args):
        """Update displayed WT/DIP ratio."""
        try:
            wt = float(self.init_WT_var.get())
            dip = float(self.init_DIP_var.get())
            if dip > 0:
                ratio = wt / dip
                self.ratio_label.config(text=f"{ratio:.3f}")
            else:
                self.ratio_label.config(text="N/A")
        except ValueError:
            self.ratio_label.config(text="Invalid")
            
    def _log(self, message):
        """Add message to status log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.status_text.update()
        
    def _validate_parameters(self):
        """Validate all parameters."""
        try:
            rfWT = float(self.rfWT_var.get())
            rfDIP = float(self.rfDIP_var.get())
            IFNst = float(self.IFNst_var.get())
            init_WT = int(self.init_WT_var.get())
            init_DIP = int(self.init_DIP_var.get())
            grid_size = int(self.grid_size_var.get())
            time = int(self.time_var.get())
            reps = int(self.reps_var.get())
            
            seed_str = self.seed_var.get().strip()
            seed = int(seed_str) if seed_str else None
            
            # Validation
            if rfWT < 0 or rfDIP < 0:
                raise ValueError("Fitness values must be non-negative")
            if init_WT < 0 or init_DIP < 0:
                raise ValueError("Initial counts must be non-negative")
            if grid_size < 10:
                raise ValueError("Grid size must be at least 10")
            if time < 1:
                raise ValueError("Time must be positive")
            if reps < 1 or reps > 100:
                raise ValueError("Replicates must be between 1 and 100")
                
            return {
                'rfWT': rfWT,
                'rfDIP': rfDIP,
                'IFNst': IFNst,
                'init_WT': init_WT,
                'init_DIP': init_DIP,
                'grid_size': grid_size,
                'time': time,
                'reps': reps,
                'seed': seed,
            }
        except ValueError as e:
            messagebox.showerror("Invalid Parameters", str(e))
            return None
            
    def _run_simulation(self):
        """Run simulation in background thread."""
        if self.is_running:
            messagebox.showwarning("Busy", "Simulation already running!")
            return
            
        params = self._validate_parameters()
        if params is None:
            return
            
        # Create config
        self.current_config = SimulationConfig(
            grid_size=params['grid_size'],
            rfWT=params['rfWT'],
            rfDIP=params['rfDIP'],
            IFNst=params['IFNst'],
            initial_WT=params['init_WT'],
            initial_DIP=params['init_DIP'],
            T=params['time'],
            n_reps=params['reps'],
            seed=params['seed'],
        )
        
        # Update UI
        self.is_running = True
        self.run_button.config(state='disabled', text="⏳ Running...")
        self.progress.start()
        
        self._log(f"Starting simulation with {params['reps']} replicates...")
        self._log(f"Grid: {params['grid_size']}×{params['grid_size']}, Time: {params['time']}h")
        self._log(f"rfWT={params['rfWT']}, rfDIP={params['rfDIP']}, IFN={params['IFNst']}")
        
        # Run in thread
        thread = threading.Thread(target=self._run_simulation_thread)
        thread.daemon = True
        thread.start()
        
    def _run_simulation_thread(self):
        """Background thread for running simulation."""
        try:
            self.results = run_replicates(self.current_config)
            self.root.after(0, self._simulation_complete)
        except Exception as e:
            self.root.after(0, lambda: self._simulation_error(str(e)))
            
    def _simulation_complete(self):
        """Handle simulation completion."""
        self.is_running = False
        self.run_button.config(state='normal', text="▶ Run Simulation")
        self.progress.stop()
        
        # Log results
        stats = aggregate_replicates(self.results)
        self._log("✓ Simulation complete!")
        self._log(f"  Peak WT: {stats['WT_mean'].max():,.0f}")
        self._log(f"  Peak DIP: {stats['DIP_mean'].max():,.0f}")
        
        # Update plot
        self._update_plot()
        
        messagebox.showinfo("Complete", "Simulation finished successfully!")
        
    def _simulation_error(self, error_msg):
        """Handle simulation error."""
        self.is_running = False
        self.run_button.config(state='normal', text="▶ Run Simulation")
        self.progress.stop()
        
        self._log(f"✗ Error: {error_msg}")
        messagebox.showerror("Simulation Error", f"An error occurred:\n{error_msg}")
        
    def _update_plot(self):
        """Update visualization based on current results and plot type."""
        if self.results is None:
            return
            
        plot_type = self.plot_type_var.get()
        self.fig.clear()
        
        stats = aggregate_replicates(self.results)
        
        if plot_type == "viral_load":
            ax = self.fig.add_subplot(111)
            self._plot_viral_load(ax, stats)
            
        elif plot_type == "nwtrel":
            ax = self.fig.add_subplot(111)
            self._plot_nwtrel(ax, stats)
            
        elif plot_type == "both":
            ax1 = self.fig.add_subplot(211)
            ax2 = self.fig.add_subplot(212)
            self._plot_viral_load(ax1, stats)
            self._plot_nwtrel(ax2, stats)
            
        self.fig.tight_layout()
        self.canvas.draw()
        
    def _plot_viral_load(self, ax, stats):
        """Plot viral load time series."""
        # WT
        ax.plot(stats['time'], stats['WT_mean'], label='WT', color='blue', linewidth=2)
        ax.fill_between(
            stats['time'],
            stats['WT_mean'] - stats['WT_std'],
            stats['WT_mean'] + stats['WT_std'],
            color='blue',
            alpha=0.2,
        )
        
        # DIP
        if np.any(stats['DIP_mean'] > 0):
            ax.plot(stats['time'], stats['DIP_mean'], label='DIP', color='orange', linewidth=2)
            ax.fill_between(
                stats['time'],
                stats['DIP_mean'] - stats['DIP_std'],
                stats['DIP_mean'] + stats['DIP_std'],
                color='orange',
                alpha=0.2,
            )
        
        ax.set_xlabel('Time (hours)', fontsize=11)
        ax.set_ylabel('Viral Load', fontsize=11)
        ax.set_title('Viral Load Over Time', fontsize=12, fontweight='bold')
        ax.set_yscale('log')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
    def _plot_nwtrel(self, ax, stats):
        """Plot NWTrel time series."""
        nwtrel_all = np.array([
            compute_NWTrel(r.WT_total, r.DIP_total) for r in self.results
        ])
        nwtrel_mean = np.mean(nwtrel_all, axis=0)
        nwtrel_std = np.std(nwtrel_all, axis=0)
        
        ax.plot(stats['time'], nwtrel_mean, color='darkblue', linewidth=2)
        ax.fill_between(
            stats['time'],
            nwtrel_mean - nwtrel_std,
            nwtrel_mean + nwtrel_std,
            color='darkblue',
            alpha=0.2,
        )
        ax.axhline(0, color='black', linestyle='--', alpha=0.5, label='NWTrel = 0')
        
        ax.set_xlabel('Time (hours)', fontsize=11)
        ax.set_ylabel('NWTrel', fontsize=11)
        ax.set_title('Relative WT Population (NWTrel)', fontsize=12, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
    def _save_data(self):
        """Save simulation data."""
        if self.results is None:
            messagebox.showwarning("No Data", "Run a simulation first!")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".h5",
            filetypes=[
                ("HDF5 files", "*.h5"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            try:
                if filename.endswith('.csv'):
                    export_timeseries_csv(self.results, filename)
                else:
                    save_results_hdf5(self.results, filename)
                    
                self._log(f"✓ Data saved to: {Path(filename).name}")
                messagebox.showinfo("Saved", f"Data saved to:\n{filename}")
            except Exception as e:
                self._log(f"✗ Save failed: {e}")
                messagebox.showerror("Save Error", f"Failed to save:\n{e}")
                
    def _save_plot(self):
        """Save current plot."""
        if self.results is None:
            messagebox.showwarning("No Plot", "Run a simulation first!")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("PDF files", "*.pdf"),
                ("SVG files", "*.svg"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            try:
                self.fig.savefig(filename, dpi=300, bbox_inches='tight')
                self._log(f"✓ Plot saved to: {Path(filename).name}")
                messagebox.showinfo("Saved", f"Plot saved to:\n{filename}")
            except Exception as e:
                self._log(f"✗ Save failed: {e}")
                messagebox.showerror("Save Error", f"Failed to save:\n{e}")
                
    def _save_config(self):
        """Save current configuration."""
        if self.current_config is None:
            params = self._validate_parameters()
            if params is None:
                return
        else:
            params = self.current_config.to_dict()
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(params, f, indent=2)
                self._log(f"✓ Config saved to: {Path(filename).name}")
                messagebox.showinfo("Saved", f"Configuration saved to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save:\n{e}")
                
    def _load_config(self):
        """Load configuration from file."""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    params = json.load(f)
                
                # Update GUI
                self.rfWT_var.set(str(params.get('rfWT', 16)))
                self.rfDIP_var.set(str(params.get('rfDIP', 20)))
                self.IFNst_var.set(str(params.get('IFNst', 0)))
                self.init_WT_var.set(str(params.get('initial_WT', 10)))
                self.init_DIP_var.set(str(params.get('initial_DIP', 100)))
                self.grid_size_var.set(str(params.get('grid_size', 200)))
                self.time_var.set(str(params.get('T', 360)))
                self.reps_var.set(str(params.get('n_reps', 5)))
                if params.get('seed') is not None:
                    self.seed_var.set(str(params['seed']))
                
                self._log(f"✓ Config loaded from: {Path(filename).name}")
                messagebox.showinfo("Loaded", f"Configuration loaded from:\n{filename}")
            except Exception as e:
                messagebox.showerror("Load Error", f"Failed to load:\n{e}")
                
    def _clear_results(self):
        """Clear current results."""
        if messagebox.askyesno("Clear Results", "Clear current simulation results?"):
            self.results = None
            self.current_config = None
            self._show_welcome_plot()
            self.status_text.delete(1.0, tk.END)
            self._log("Results cleared. Ready for new simulation.")


def launch_gui():
    """Launch the GUI application."""
    root = tk.Tk()
    app = DIPIFNGUI(root)
    root.mainloop()


if __name__ == '__main__':
    launch_gui()

