#!/usr/bin/env python3
"""
Launch the DIP-IFN GUI application.

Usage:
    python run_gui.py
    
Or from within Python:
    from dip_ifn_abm import launch_gui
    launch_gui()
"""

if __name__ == '__main__':
    from dip_ifn_abm.gui import launch_gui
    launch_gui()

