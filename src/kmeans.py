"""KMeansClusterer implementation extension point (TASK 05)."""

import numpy as np
from .contracts import BaseClusterer, validate_features


class KMeansClusterer(BaseClusterer):
    """Scaffold for the KMeansClusterer clustering algorithm."""

    def __init__(self, n_clusters: int, random_state: int = 42) -> None:
        """Store and validate algorithm configuration."""
        super().__init__()
        if n_clusters < 1:
            raise ValueError("n_clusters must be positive.")
        self.n_clusters = n_clusters
        self.random_state = random_state

    def fit(self, X: np.ndarray) -> "KMeansClusterer":
        """Fit on numeric features X and populate result_; return self."""
        validate_features(X)
        self.result_ = None
        raise NotImplementedError("TASK 05: implement KMeansClusterer.fit.")
