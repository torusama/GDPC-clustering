"""DPC implementation extension point (TASK 04)."""

import numpy as np
from .contracts import BaseClusterer, validate_features


class DPC(BaseClusterer):
    """Scaffold for the DPC clustering algorithm."""

    def __init__(self, dc: float, n_clusters: int) -> None:
        """Store and validate algorithm configuration."""
        super().__init__()
        if dc <= 0 or n_clusters < 1:
            raise ValueError("dc and n_clusters must be positive.")
        self.dc = dc
        self.n_clusters = n_clusters

    def fit(self, X: np.ndarray) -> "DPC":
        """Fit on numeric features X and populate result_; return self."""
        validate_features(X)
        self.result_ = None
        raise NotImplementedError("TASK 04: implement DPC.fit.")
