"""Plotting extension point (TASK 05)."""

from pathlib import Path
import numpy as np


def plot_clusters(X: np.ndarray, labels: np.ndarray, output: Path) -> Path:
    """Save a labeled scatter plot (reduce to 2-D only for visualization)."""
    raise NotImplementedError("TASK 05: implement plotting utilities.")
