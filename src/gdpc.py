"""GDPC implementation extension point (TASK 03)."""

import numpy as np
from .contracts import BaseClusterer, validate_features


class GDPC(BaseClusterer):
    """Scaffold for the GDPC clustering algorithm."""

    def __init__(self, dc: float, core_ratio: float = 0.7) -> None:
        """Store and validate algorithm configuration."""
        super().__init__()
        if dc <= 0 or not 0 < core_ratio <= 1:
            raise ValueError("dc must be positive and core_ratio in (0, 1].")
        self.dc = dc
        self.core_ratio = core_ratio

    def fit(self, X: np.ndarray) -> "GDPC":
        """Fit on numeric features X and populate result_; return self."""
        validate_features(X)
        self.result_ = None
        raise NotImplementedError("TASK 03: implement GDPC.fit.")
