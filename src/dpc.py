"""Density peaks with cutoff density and deterministic automatic centers."""
import numpy as np
from scipy.spatial.distance import cdist
from .contracts import BaseClusterer, ClusteringResult, validate_features


class DPC(BaseClusterer):
    """Cutoff DPC; density ties follow input index, centers rank rho * delta."""

    def __init__(self, dc: float, n_clusters: int) -> None:
        super().__init__()
        if not np.isfinite(dc) or dc <= 0 or isinstance(n_clusters, bool) or not isinstance(n_clusters, (int, np.integer)) or n_clusters < 1:
            raise ValueError("dc must be finite positive and n_clusters a positive integer.")
        self.dc, self.n_clusters = float(dc), int(n_clusters)

    def fit(self, X: np.ndarray) -> "DPC":
        """Fit with O(n) distance workspace; return self with decision diagnostics."""
        self.result_ = None
        X = validate_features(X)
        n = len(X)
        if self.n_clusters > n:
            raise ValueError("n_clusters cannot exceed sample count.")
        rho = np.empty(n, dtype=int)
        # Rowwise computation avoids a persistent n-by-n distance matrix.
        for i in range(n):
            rho[i] = np.count_nonzero(cdist(X[i:i+1], X)[0] < self.dc) - 1
        order = np.lexsort((np.arange(n), -rho))
        delta = np.zeros(n)
        parent = np.full(n, -1, dtype=int)
        delta[order[0]] = cdist(X[order[:1]], X).max()
        for rank in range(1, n):
            i = order[rank]
            earlier = order[:rank]
            distances = cdist(X[i:i+1], X[earlier])[0]
            nearest = np.argmin(distances)
            parent[i], delta[i] = earlier[nearest], distances[nearest]
        gamma = rho * delta
        ranked = np.lexsort((np.arange(n), -rho, -gamma))
        # Include the density root so every propagation chain has a label.
        centers = [int(order[0])]
        centers.extend(int(i) for i in ranked if i != order[0])
        centers = np.asarray(centers[:self.n_clusters], dtype=int)
        labels = np.full(n, -1, dtype=int)
        labels[centers] = np.arange(len(centers))
        for i in order:
            if labels[i] == -1:
                labels[i] = labels[parent[i]]
        self.result_ = ClusteringResult(labels, X[centers].copy(), {
            "center_indices": centers.tolist(), "rho": rho.tolist(),
            "delta": delta.tolist(), "gamma": gamma.tolist(),
            "parent_indices": parent.tolist(), "dc": self.dc,
            "n_clusters": self.n_clusters, "density": "cutoff_excludes_self",
            "tie_policy": "density_descending_then_input_index",
            "center_policy": "density_root_then_gamma_descending",
        })
        return self
