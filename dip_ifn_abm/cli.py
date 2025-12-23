"""
Command-line interface for DIP-IFN simulations.
"""

import argparse
import sys
from pathlib import Path

from .config import SimulationConfig, ParameterSweepConfig
from .simulation import run_simulation, run_replicates
from .experiments import run_parameter_sweep, ExperimentManager
from .io import (
    save_results_hdf5,
    save_results_pickle,
    load_results_hdf5,
    load_results_pickle,
    save_sweep_results,
    load_sweep_results,
    export_timeseries_csv,
    save_config_yaml,
    load_config_yaml,
)
from .plotting import (
    plot_viral_load_timeseries,
    plot_heatmap,
    plot_spatial_snapshot,
)
import matplotlib.pyplot as plt


def cmd_run(args):
    """Run a single simulation condition."""
    config = SimulationConfig(
        grid_size=args.grid_size,
        rfWT=args.rfWT,
        rfDIP=args.rfDIP,
        IFNst=args.IFNst,
        initial_WT=args.initial_WT,
        initial_DIP=args.initial_DIP,
        T=args.time,
        n_reps=args.reps,
        seed=args.seed,
    )
    
    print(f"Running simulation:")
    print(f"  rfWT={config.rfWT}, rfDIP={config.rfDIP}")
    print(f"  IFNst={config.IFNst}")
    print(f"  Initial: WT={config.initial_WT}, DIP={config.initial_DIP}")
    print(f"  Replicates: {config.n_reps}")
    
    # Parse snapshots
    save_snapshots = None
    if args.snapshots:
        save_snapshots = [int(t) for t in args.snapshots.split(',')]
    
    # Run simulation
    results = run_replicates(config, save_snapshots=save_snapshots)
    
    # Save results
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if args.format == 'hdf5':
        save_results_hdf5(results, str(output_path))
    elif args.format == 'pickle':
        save_results_pickle(results, str(output_path))
    else:
        print(f"Unknown format: {args.format}")
        return
    
    print(f"Results saved to: {output_path}")
    
    # Export CSV if requested
    if args.export_csv:
        csv_path = output_path.with_suffix('.csv')
        export_timeseries_csv(results, str(csv_path))
        print(f"CSV exported to: {csv_path}")
    
    # Generate plot if requested
    if args.plot:
        plot_path = output_path.with_suffix('.png')
        fig = plot_viral_load_timeseries(
            [results],
            labels=[f"rfWT={config.rfWT}, rfDIP={config.rfDIP}"],
            title="Viral Load Over Time",
        )
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to: {plot_path}")


def cmd_sweep(args):
    """Run a parameter sweep."""
    # Load or create base config
    if args.config:
        base_config = load_config_yaml(args.config)
    else:
        base_config = SimulationConfig(
            T=args.time,
            n_reps=args.reps,
            seed=args.seed,
        )
    
    # Parse parameter ranges
    rfWT_values = [float(x) for x in args.rfWT.split(',')]
    rfDIP_values = [float(x) for x in args.rfDIP.split(',')]
    IFNst_values = [float(x) for x in args.IFNst.split(',')]
    
    # Parse initial conditions
    initial_conditions = []
    for ic in args.initial_conditions.split(';'):
        wt, dip = ic.split(',')
        initial_conditions.append((int(wt), int(dip)))
    
    # Create sweep config
    sweep_config = ParameterSweepConfig(
        rfWT_values=rfWT_values,
        rfDIP_values=rfDIP_values,
        IFNst_values=IFNst_values,
        initial_conditions=initial_conditions,
        base_config=base_config,
        n_jobs=args.n_jobs,
    )
    
    print(f"Running parameter sweep:")
    print(f"  rfWT values: {rfWT_values}")
    print(f"  rfDIP values: {rfDIP_values}")
    print(f"  IFNst values: {IFNst_values}")
    print(f"  Initial conditions: {initial_conditions}")
    print(f"  Total simulations: {sweep_config.count_total_simulations()}")
    print(f"  Parallel jobs: {args.n_jobs}")
    
    # Run sweep
    results_dict = run_parameter_sweep(sweep_config)
    
    # Save results
    save_sweep_results(results_dict, args.output, format=args.format)
    print(f"Sweep results saved to: {args.output}")


def cmd_plot(args):
    """Generate plots from saved results."""
    # Load results
    if args.format == 'hdf5':
        results = load_results_hdf5(args.input)
    elif args.format == 'pickle':
        results = load_results_pickle(args.input)
    else:
        print(f"Unknown format: {args.format}")
        return
    
    print(f"Loaded {len(results)} replicates")
    
    # Generate plot
    config = results[0].config
    fig = plot_viral_load_timeseries(
        [results],
        labels=[f"rfWT={config.rfWT}, rfDIP={config.rfDIP}, IFN={config.IFNst}"],
        title="Viral Load Over Time",
    )
    
    # Save plot
    plt.savefig(args.output, dpi=args.dpi, bbox_inches='tight')
    print(f"Plot saved to: {args.output}")


def cmd_export(args):
    """Export results to CSV."""
    # Load results
    if args.format == 'hdf5':
        results = load_results_hdf5(args.input)
    elif args.format == 'pickle':
        results = load_results_pickle(args.input)
    else:
        print(f"Unknown format: {args.format}")
        return
    
    # Export
    export_timeseries_csv(results, args.output)
    print(f"CSV exported to: {args.output}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="DIP-IFN Agent-Based Model",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run a single simulation condition')
    run_parser.add_argument('--rfWT', type=float, required=True, help='WT reproduction fitness')
    run_parser.add_argument('--rfDIP', type=float, required=True, help='DIP reproduction fitness')
    run_parser.add_argument('--IFNst', type=float, default=0.0, help='IFN strength (default: 0)')
    run_parser.add_argument('--initial-WT', type=int, default=10, help='Initial WT count (default: 10)')
    run_parser.add_argument('--initial-DIP', type=int, default=100, help='Initial DIP count (default: 100)')
    run_parser.add_argument('--time', type=int, default=360, help='Simulation time in hours (default: 360)')
    run_parser.add_argument('--reps', type=int, default=10, help='Number of replicates (default: 10)')
    run_parser.add_argument('--grid-size', type=int, default=1000, help='Grid size (default: 1000)')
    run_parser.add_argument('--seed', type=int, default=None, help='Random seed')
    run_parser.add_argument('--output', type=str, required=True, help='Output file path')
    run_parser.add_argument('--format', type=str, default='hdf5', choices=['hdf5', 'pickle'], help='Output format')
    run_parser.add_argument('--snapshots', type=str, help='Time points for spatial snapshots (comma-separated)')
    run_parser.add_argument('--plot', action='store_true', help='Generate plot')
    run_parser.add_argument('--export-csv', action='store_true', help='Export to CSV')
    run_parser.set_defaults(func=cmd_run)
    
    # Sweep command
    sweep_parser = subparsers.add_parser('sweep', help='Run parameter sweep')
    sweep_parser.add_argument('--rfWT', type=str, required=True, help='WT rf values (comma-separated)')
    sweep_parser.add_argument('--rfDIP', type=str, required=True, help='DIP rf values (comma-separated)')
    sweep_parser.add_argument('--IFNst', type=str, default='0,1,250,500', help='IFN strength values (comma-separated)')
    sweep_parser.add_argument('--initial-conditions', type=str, default='1,100;10,100;100,100',
                              help='Initial conditions (semicolon-separated pairs: WT,DIP;WT,DIP;...)')
    sweep_parser.add_argument('--time', type=int, default=360, help='Simulation time in hours (default: 360)')
    sweep_parser.add_argument('--reps', type=int, default=10, help='Number of replicates (default: 10)')
    sweep_parser.add_argument('--seed', type=int, default=None, help='Random seed')
    sweep_parser.add_argument('--config', type=str, help='Base config YAML file')
    sweep_parser.add_argument('--n-jobs', type=int, default=1, help='Number of parallel jobs (default: 1)')
    sweep_parser.add_argument('--output', type=str, required=True, help='Output directory')
    sweep_parser.add_argument('--format', type=str, default='hdf5', choices=['hdf5', 'pickle'], help='Output format')
    sweep_parser.set_defaults(func=cmd_sweep)
    
    # Plot command
    plot_parser = subparsers.add_parser('plot', help='Generate plots from results')
    plot_parser.add_argument('--input', type=str, required=True, help='Input file')
    plot_parser.add_argument('--output', type=str, required=True, help='Output plot file')
    plot_parser.add_argument('--format', type=str, default='hdf5', choices=['hdf5', 'pickle'], help='Input format')
    plot_parser.add_argument('--dpi', type=int, default=300, help='Plot DPI (default: 300)')
    plot_parser.set_defaults(func=cmd_plot)
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export results to CSV')
    export_parser.add_argument('--input', type=str, required=True, help='Input file')
    export_parser.add_argument('--output', type=str, required=True, help='Output CSV file')
    export_parser.add_argument('--format', type=str, default='hdf5', choices=['hdf5', 'pickle'], help='Input format')
    export_parser.set_defaults(func=cmd_export)
    
    # Parse and run
    args = parser.parse_args()
    
    if not hasattr(args, 'func'):
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == '__main__':
    main()

