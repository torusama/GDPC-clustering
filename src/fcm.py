"""FCM implementation extension point (TASK 05)."""

import numpy as np
from .contracts import BaseClusterer, validate_features


class FCM(BaseClusterer):
    """Scaffold for the FCM clustering algorithm."""

    def __init__(self, n_clusters: int, m: float = 2.0, max_iter: int = 300, tol: float = 1e-5, random_state: int = 42) -> None:
        """Store and validate algorithm configuration."""
        super().__init__()
        if n_clusters < 1 or m <= 1 or max_iter < 1 or tol <= 0:
            raise ValueError("Invalid FCM configuration.")
        self.n_clusters = n_clusters
        self.m = m
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state

    def fit(self, X: np.ndarray) -> "FCM":
        """Fit on numeric features X and populate result_; return self."""
        validate_features(X)
        self.result_ = None
        raise NotImplementedError("TASK 05: implement FCM.fit.")
