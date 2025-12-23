#!/usr/bin/env python3
"""
Quick demo of the DIP-IFN simulation framework.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

from dip_ifn_abm import SimulationConfig, run_replicates
from dip_ifn_abm.metrics import aggregate_replicates

print("="*60)
print("DIP-IFN Agent-Based Model - Quick Demo")
print("="*60)

# Configure a small, fast simulation
config = SimulationConfig(
    grid_size=200,       # Smaller grid for speed
    rfWT=16.0,
    rfDIP=20.0,
    IFNst=0.0,          # No interferon
    initial_WT=10,
    initial_DIP=100,
    T=100,              # 100 hours instead of 360
    n_reps=3,           # Just 3 replicates
    seed=42,
)

print("\n📋 Configuration:")
print(f"  Grid size: {config.grid_size}×{config.grid_size}")
print(f"  rfWT: {config.rfWT}, rfDIP: {config.rfDIP}")
print(f"  IFN strength: {config.IFNst}")
print(f"  Initial WT/DIP: {config.initial_WT}/{config.initial_DIP}")
print(f"  Simulation time: {config.T} hours")
print(f"  Replicates: {config.n_reps}")

print("\n🚀 Running simulation...")
results = run_replicates(config, n_reps=config.n_reps)

print("\n✅ Simulation complete!")

# Analyze results
stats = aggregate_replicates(results)

print("\n📊 Results:")
print(f"  Peak WT load: {stats['WT_mean'].max():,.0f} ± {stats['WT_std'][np.argmax(stats['WT_mean'])]:,.0f}")
print(f"  Peak DIP load: {stats['DIP_mean'].max():,.0f} ± {stats['DIP_std'][np.argmax(stats['DIP_mean'])]:,.0f}")
print(f"  Final WT load: {stats['WT_mean'][-1]:,.0f}")
print(f"  Final DIP load: {stats['DIP_mean'][-1]:,.0f}")

# Check when WT > DIP
for i, result in enumerate(results):
    time_wt_greater = result.get_time_wt_greater_dip()
    print(f"  Replicate {i+1}: WT > DIP at t = {time_wt_greater:.1f} hours")

# Create plot
print("\n📈 Generating plot...")
fig, ax = plt.subplots(figsize=(10, 6))

# Plot WT
ax.plot(stats['time'], stats['WT_mean'], label='WT', color='blue', linewidth=2)
ax.fill_between(
    stats['time'],
    stats['WT_mean'] - stats['WT_std'],
    stats['WT_mean'] + stats['WT_std'],
    color='blue',
    alpha=0.2,
)

# Plot DIP
ax.plot(stats['time'], stats['DIP_mean'], label='DIP', color='orange', linewidth=2)
ax.fill_between(
    stats['time'],
    stats['DIP_mean'] - stats['DIP_std'],
    stats['DIP_mean'] + stats['DIP_std'],
    color='orange',
    alpha=0.2,
)

ax.set_xlabel('Time (hours)', fontsize=12)
ax.set_ylabel('Viral Load', fontsize=12)
ax.set_title('DIP-IFN Simulation: Viral Load Over Time', fontsize=14)
ax.set_yscale('log')
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('demo_result.png', dpi=150, bbox_inches='tight')
print("  Saved plot to: demo_result.png")

print("\n" + "="*60)
print("✨ Demo complete! Framework is working perfectly.")
print("="*60)
print("\n💡 Next steps:")
print("  - See QUICKSTART.md for more examples")
print("  - Try: python -m dip_ifn_abm.cli run --help")
print("  - Open notebooks in dip_ifn_abm/notebooks/")

