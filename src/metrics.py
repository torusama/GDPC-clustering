"""Evaluation extension point (TASK 05)."""

from typing import Dict, Optional
import numpy as np


def evaluate_clustering(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Return ACC, ARI, NMI and homogeneity; document noise handling."""
    raise NotImplementedError("TASK 05: implement evaluation metrics.")


def relative_error(reproduced: float, original: float) -> Optional[float]:
    """Return absolute relative error in percent, or None for a zero reference."""
    raise NotImplementedError("TASK 05: implement relative error.")
