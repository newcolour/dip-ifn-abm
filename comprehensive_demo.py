#!/usr/bin/env python3
"""
Comprehensive demonstration of the DIP-IFN framework capabilities.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from dip_ifn_abm import (
    SimulationConfig,
    run_replicates,
    ParameterSweepConfig,
    run_parameter_sweep,
)
from dip_ifn_abm.metrics import (
    aggregate_replicates,
    compute_NWTrel,
    build_time_wt_greater_dip_heatmap,
)
from dip_ifn_abm.plotting import plot_heatmap

print("\n" + "="*70)
print("  DIP-IFN AGENT-BASED MODEL - COMPREHENSIVE DEMONSTRATION")
print("="*70)

# ============================================================================
# Test 1: Compare IFN effects
# ============================================================================
print("\n📊 TEST 1: Effect of Interferon on Viral Dynamics")
print("-" * 70)

conditions = [
    {"IFNst": 0, "label": "No IFN", "color": "blue"},
    {"IFNst": 1, "label": "Strong IFN", "color": "red"},
]

results_by_ifn = {}

for cond in conditions:
    print(f"  Running: {cond['label']}...")
    config = SimulationConfig(
        grid_size=150,
        rfWT=16.0,
        rfDIP=20.0,
        IFNst=cond['IFNst'],
        initial_WT=10,
        initial_DIP=100,
        T=80,
        n_reps=3,
        seed=42,
    )
    results = run_replicates(config)
    results_by_ifn[cond['label']] = results
    
    stats = aggregate_replicates(results)
    print(f"    Peak WT: {stats['WT_mean'].max():,.0f}")
    print(f"    Peak DIP: {stats['DIP_mean'].max():,.0f}")

# Plot comparison
fig, ax = plt.subplots(figsize=(10, 6))

for cond in conditions:
    label = cond['label']
    color = cond['color']
    stats = aggregate_replicates(results_by_ifn[label])
    
    ax.plot(stats['time'], stats['WT_mean'], label=f'{label} (WT)', 
            color=color, linewidth=2)
    ax.fill_between(
        stats['time'],
        stats['WT_mean'] - stats['WT_std'],
        stats['WT_mean'] + stats['WT_std'],
        color=color,
        alpha=0.15,
    )

ax.set_xlabel('Time (hours)', fontsize=12)
ax.set_ylabel('WT Viral Load', fontsize=12)
ax.set_title('Effect of Interferon on WT Viral Load', fontsize=14, fontweight='bold')
ax.set_yscale('log')
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('test1_ifn_effect.png', dpi=150, bbox_inches='tight')
print("  ✓ Plot saved: test1_ifn_effect.png")

# ============================================================================
# Test 2: Parameter sweep (small scale)
# ============================================================================
print("\n📊 TEST 2: Mini Parameter Sweep")
print("-" * 70)

base_config = SimulationConfig(
    grid_size=100,
    T=60,
    n_reps=2,
    seed=42,
)

sweep_config = ParameterSweepConfig(
    rfWT_values=[12, 16, 20],
    rfDIP_values=[12, 16, 20],
    IFNst_values=[0],
    initial_conditions=[(10, 100)],
    base_config=base_config,
    n_jobs=1,
)

print(f"  Total simulations: {sweep_config.count_total_simulations()}")
print(f"  Running sweep...")

results_dict = run_parameter_sweep(sweep_config, show_progress=False)

# Filter for our single condition
filtered_results = {
    (rfWT, rfDIP): results
    for (rfWT, rfDIP, IFNst, init_WT, init_DIP), results in results_dict.items()
    if IFNst == 0
}

# Build heatmap
rfWT_vals = [12, 16, 20]
rfDIP_vals = [12, 16, 20]

heatmap = build_time_wt_greater_dip_heatmap(
    filtered_results,
    rfWT_vals,
    rfDIP_vals,
)

print(f"  ✓ Sweep complete: {len(filtered_results)} conditions")
print(f"\n  Heatmap values (Time when WT > DIP):")
for i, rfWT in enumerate(rfWT_vals):
    row = []
    for j, rfDIP in enumerate(rfDIP_vals):
        row.append(f"{heatmap[i, j]:5.0f}h")
    print(f"    rfWT={rfWT}: {' | '.join(row)}")

# Plot heatmap
fig = plot_heatmap(
    heatmap,
    rfWT_vals,
    rfDIP_vals,
    title='Time when WT > DIP (hours)',
    cmap='RdYlGn_r',
    vmin=0,
    vmax=100,
    cbar_label='Time (hours)',
    figsize=(8, 6),
)
plt.savefig('test2_heatmap.png', dpi=150, bbox_inches='tight')
print("  ✓ Heatmap saved: test2_heatmap.png")

# ============================================================================
# Test 3: NWTrel metric
# ============================================================================
print("\n📊 TEST 3: NWTrel Metric (WT-DIP Balance)")
print("-" * 70)

config = SimulationConfig(
    grid_size=150,
    rfWT=16.0,
    rfDIP=20.0,
    IFNst=0,
    initial_WT=10,
    initial_DIP=100,
    T=100,
    n_reps=5,
    seed=42,
)

print("  Running simulation...")
results = run_replicates(config)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot viral loads
stats = aggregate_replicates(results)
axes[0].plot(stats['time'], stats['WT_mean'], label='WT', color='blue', linewidth=2)
axes[0].plot(stats['time'], stats['DIP_mean'], label='DIP', color='orange', linewidth=2)
axes[0].set_xlabel('Time (hours)', fontsize=11)
axes[0].set_ylabel('Viral Load', fontsize=11)
axes[0].set_title('Viral Loads', fontsize=12, fontweight='bold')
axes[0].set_yscale('log')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Plot NWTrel
nwtrel_all = np.array([compute_NWTrel(r.WT_total, r.DIP_total) for r in results])
nwtrel_mean = np.mean(nwtrel_all, axis=0)
nwtrel_std = np.std(nwtrel_all, axis=0)

axes[1].plot(stats['time'], nwtrel_mean, color='darkblue', linewidth=2)
axes[1].fill_between(
    stats['time'],
    nwtrel_mean - nwtrel_std,
    nwtrel_mean + nwtrel_std,
    color='darkblue',
    alpha=0.2,
)
axes[1].axhline(0, color='black', linestyle='--', alpha=0.5)
axes[1].set_xlabel('Time (hours)', fontsize=11)
axes[1].set_ylabel('NWTrel', fontsize=11)
axes[1].set_title('Relative WT Population', fontsize=12, fontweight='bold')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('test3_nwtrel.png', dpi=150, bbox_inches='tight')
print("  ✓ Plot saved: test3_nwtrel.png")

# Time when WT > DIP
times_wt_greater = [r.get_time_wt_greater_dip() for r in results]
print(f"  Mean time WT > DIP: {np.mean(times_wt_greater):.1f} ± {np.std(times_wt_greater):.1f} hours")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "="*70)
print("  ✅ ALL TESTS COMPLETED SUCCESSFULLY!")
print("="*70)
print("\n📁 Generated files:")
print("  • test1_ifn_effect.png   - IFN effect on viral load")
print("  • test2_heatmap.png       - Parameter sweep heatmap")
print("  • test3_nwtrel.png        - NWTrel analysis")
print("\n🎯 Framework capabilities demonstrated:")
print("  ✓ Single simulations with replicates")
print("  ✓ IFN protection mechanism")
print("  ✓ Parameter sweeps with heatmaps")
print("  ✓ NWTrel metric calculation")
print("  ✓ Statistical aggregation")
print("  ✓ High-quality visualizations")
print("\n💡 The framework is ready for scientific use!")
print("   See README.md and QUICKSTART.md for more details.")
print("="*70 + "\n")

