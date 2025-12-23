"""
Interferon generation and diffusion module.
"""

import numpy as np
from scipy import ndimage


class InterferonField:
    """
    Manage interferon concentration and diffusion on 2D lattice.
    
    Parameters
    ----------
    width : int
        Grid width
    height : int
        Grid height
    IFNc : float
        Initial IFN concentration when cell becomes infected
    IFNst : float
        IFN strength parameter (0=none, 1=very strong, 250=medium, 500=weak)
    IFNstv : float
        IFN strength scaling value
    rng : np.random.Generator
        Random number generator
    """
    
    def __init__(
        self,
        width: int,
        height: int,
        IFNc: float = 100.0,
        IFNst: float = 0.0,
        IFNstv: float = 50.0,
        rng: np.random.Generator = None,
    ):
        self.width = width
        self.height = height
        self.IFNc = IFNc
        self.IFNst = IFNst
        self.IFNstv = IFNstv
        self.rng = rng if rng is not None else np.random.default_rng()
        
        # IFN concentration field
        self.concentration = np.zeros((height, width), dtype=np.float32)
        
        # Protection thresholds (sampled once per cell)
        self.protection_threshold = self._sample_protection_thresholds()
        
        # Track which cells have generated IFN
        self.has_generated = np.zeros((height, width), dtype=bool)
    
    def _sample_protection_thresholds(self) -> np.ndarray:
        """
        Sample protection thresholds for each cell.
        
        Returns
        -------
        np.ndarray
            Protection threshold for each cell
        """
        if self.IFNst == 0:
            # No protection when IFN is disabled
            return np.full((self.height, self.width), np.inf, dtype=np.float32)
        
        # Uniform random threshold in [0, (IFNst * IFNstv) / 50]
        max_threshold = (self.IFNst * self.IFNstv) / 50.0
        thresholds = self.rng.uniform(0, max_threshold, size=(self.height, self.width))
        return thresholds.astype(np.float32)
    
    def generate_ifn(self, newly_infected_mask: np.ndarray):
        """
        Generate IFN at newly infected cells.
        
        Parameters
        ----------
        newly_infected_mask : np.ndarray
            Boolean mask of newly infected cells
        """
        # Generate IFN only for cells that haven't generated yet
        generate_mask = newly_infected_mask & ~self.has_generated
        self.concentration[generate_mask] = self.IFNc
        self.has_generated[generate_mask] = True
    
    def diffuse(self):
        """
        Perform one diffusion step.
        
        IFN spreads to 8 neighbors and the source cell.
        Each of the 9 cells (8 neighbors + source) receives 1/9 of the concentration.
        """
        if self.IFNst == 0:
            # No diffusion when IFN is disabled
            return
        
        # Diffusion kernel: spread to 8 neighbors + self (9 cells total)
        kernel = np.ones((3, 3), dtype=np.float32) / 9.0
        
        # Apply diffusion with periodic boundary conditions ('wrap' mode)
        self.concentration = ndimage.convolve(
            self.concentration,
            kernel,
            mode='wrap',
        )
    
    def is_protected(self, i: int = None, j: int = None) -> bool:
        """
        Check if a cell (or cells) is protected from infection.
        
        Parameters
        ----------
        i : int, optional
            Row index (if None, returns mask for all cells)
        j : int, optional
            Column index (if None, returns mask for all cells)
        
        Returns
        -------
        bool or np.ndarray
            Protection status
        """
        if self.IFNst == 0:
            # No protection when IFN is disabled
            if i is None:
                return np.zeros((self.height, self.width), dtype=bool)
            return False
        
        if i is None:
            # Return mask for all cells
            return self.concentration > self.protection_threshold
        else:
            # Return status for specific cell
            return self.concentration[i, j] > self.protection_threshold[i, j]
    
    def get_protection_mask(self) -> np.ndarray:
        """
        Get boolean mask of protected cells.
        
        Returns
        -------
        np.ndarray
            Boolean array of shape (height, width)
        """
        return self.is_protected()
    
    def reset_generation_tracking(self):
        """Reset the tracking of which cells have generated IFN."""
        self.has_generated = np.zeros((self.height, self.width), dtype=bool)
    
    def copy(self):
        """
        Create a deep copy of the interferon field.
        
        Returns
        -------
        InterferonField
            Copy of the field
        """
        new_field = InterferonField(
            self.width,
            self.height,
            self.IFNc,
            self.IFNst,
            self.IFNstv,
            self.rng,
        )
        
        new_field.concentration = self.concentration.copy()
        new_field.protection_threshold = self.protection_threshold.copy()
        new_field.has_generated = self.has_generated.copy()
        
        return new_field

