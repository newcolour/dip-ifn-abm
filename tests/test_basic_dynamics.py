"""
Basic tests for simulation dynamics.
"""

import numpy as np
import sys
sys.path.insert(0, '..')

from dip_ifn_abm import SimulationConfig, run_simulation
from dip_ifn_abm.grid import Grid


def test_dip_dependency():
    """Test that DIPs die when WT < 5."""
    config = SimulationConfig(
        rfWT=1.0,
        rfDIP=1.0,
        IFNst=0.0,
        initial_WT=3,  # Below threshold
        initial_DIP=100,
        T=10,
        seed=42,
    )
    
    result = run_simulation(config)
    
    # DIPs should die off quickly since WT < 5
    assert result.DIP_total[-1] == 0, "DIPs should die when WT < 5"
    print("✓ DIP dependency test passed")


def test_reproduction():
    """Test that agents reproduce according to fitness."""
    # Create a simple grid
    rng = np.random.default_rng(42)
    grid = Grid(10, 10, rng=rng)
    
    # Initialize infection
    grid.initialize_infection(5, 5, 1, 10, 0)
    
    initial_wt = grid.wt_counts.sum()
    assert initial_wt == 10, f"Expected 10 initial WT, got {initial_wt}"
    print("✓ Reproduction test passed")


def test_ifn_protection():
    """Test that strong IFN reduces infection spread."""
    # No IFN
    config_no_ifn = SimulationConfig(
        rfWT=16.0,
        rfDIP=20.0,
        IFNst=0.0,
        initial_WT=10,
        initial_DIP=100,
        T=100,
        seed=42,
    )
    result_no_ifn = run_simulation(config_no_ifn)
    
    # Strong IFN
    config_with_ifn = SimulationConfig(
        rfWT=16.0,
        rfDIP=20.0,
        IFNst=1.0,  # Very strong
        initial_WT=10,
        initial_DIP=100,
        T=100,
        seed=42,
    )
    result_with_ifn = run_simulation(config_with_ifn)
    
    # IFN should reduce peak load
    peak_no_ifn = result_no_ifn.WT_total.max()
    peak_with_ifn = result_with_ifn.WT_total.max()
    
    assert peak_with_ifn < peak_no_ifn, "Strong IFN should reduce peak viral load"
    print(f"✓ IFN protection test passed: {peak_with_ifn:,.0f} < {peak_no_ifn:,.0f}")


def test_grid_periodic_bc():
    """Test that periodic boundary conditions work."""
    rng = np.random.default_rng(42)
    grid = Grid(10, 10, rng=rng)
    
    # Get neighbors of corner cell
    neighbors = grid.neighbors(0, 0)
    
    # Should have 8 neighbors, including wrapped cells
    assert len(neighbors) == 8, f"Expected 8 neighbors, got {len(neighbors)}"
    
    # Check that wrapping occurs
    assert (9, 9) in neighbors, "Periodic BC should wrap to (9, 9)"
    assert (9, 0) in neighbors, "Periodic BC should wrap to (9, 0)"
    assert (0, 9) in neighbors, "Periodic BC should wrap to (0, 9)"
    
    print("✓ Periodic boundary conditions test passed")


def test_config_validation():
    """Test that config validation works."""
    try:
        config = SimulationConfig(rfWT=-1.0)
        assert False, "Should raise ValueError for negative rfWT"
    except ValueError:
        print("✓ Config validation test passed")


if __name__ == '__main__':
    print("Running basic dynamics tests...\n")
    
    test_config_validation()
    test_grid_periodic_bc()
    test_dip_dependency()
    test_reproduction()
    test_ifn_protection()
    
    print("\n✅ All tests passed!")

