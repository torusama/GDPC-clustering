"""Exact cutoff DPC with the project's deterministic baseline policies."""

from numbers import Real

import numpy as np
from scipy.spatial.distance import cdist

from .contracts import BaseClusterer, ClusteringResult, validate_features


# compute finite Euclidean distances without a feature broadcast tensor.
def _euclidean_distances(first: np.ndarray, second: np.ndarray) -> np.ndarray:
    """Return distances (len(first), len(second)); reject numerical overflow."""
    distances = cdist(first, second, metric="euclidean")
    if not np.isfinite(distances).all():
        raise ValueError("Euclidean distances overflow; rescale the input features.")
    return distances


# build the full distance matrix for small datasets and mathematical checks.
def compute_distance_matrix(X: np.ndarray) -> np.ndarray:
    """Return the Euclidean matrix (n, n) for finite features X (n, d).

    Uses O(n squared) storage. Duplicates have zero distance; a singleton
    returns [[0]]. Invalid features or overflowing distances raise ValueError.
    The caller's feature matrix is never changed.
    """
    features = validate_features(X)
    return _euclidean_distances(features, features)


class DPC(BaseClusterer):
    """Cutoff DPC with supplied k, a forced density root and gamma ranking.

    Equal densities follow input index rather than the paper's strict rho
    inequality. These are team policies, not automatic cluster-count discovery.
    """

    # validate the cutoff, cluster count and optional distance storage mode.
    def __init__(self, dc: float, n_clusters: int, distance_mode: str = "rowwise") -> None:
        """Configure dc > 0, integer k >= 1, and rowwise or full distances.

        Rowwise uses O(n*d + n) auxiliary space; full keeps an O(n squared)
        matrix during fit. Both exact modes have O(n squared * d) time.
        """
        super().__init__()
        if isinstance(dc, (bool, np.bool_)) or not isinstance(dc, Real):
            raise ValueError("dc must be a finite positive number.")
        if not np.isfinite(dc) or dc <= 0:
            raise ValueError("dc must be a finite positive number.")
        if isinstance(n_clusters, (bool, np.bool_)):
            raise ValueError("n_clusters must be a positive integer.")
        if not isinstance(n_clusters, (int, np.integer)) or n_clusters < 1:
            raise ValueError("n_clusters must be a positive integer.")
        if distance_mode not in ("rowwise", "full"):
            raise ValueError("distance_mode must be 'rowwise' or 'full'.")
        self.dc = float(dc)
        self.n_clusters = int(n_clusters)
        self.distance_mode = distance_mode

    # count other samples whose distance is strictly below the cutoff.
    def _compute_density(self, features: np.ndarray, distance_matrix) -> np.ndarray:
        """Return rho (n,) from X (n, d) and an optional distance matrix (n, n).

        Excludes the sample's own index but counts distinct duplicate samples.
        Only one distance row is allocated when distance_matrix is None.
        """
        density = np.empty(len(features), dtype=int)
        for index in range(len(features)):
            if distance_matrix is None:
                distances = _euclidean_distances(features[index:index + 1], features)[0]
            else:
                distances = distance_matrix[index]
            density[index] = np.count_nonzero(distances < self.dc) - 1
        return density

    # find the nearest predecessor in the deterministic density order.
    def _compute_separation(self, features: np.ndarray, order: np.ndarray, distance_matrix):
        """Return delta (n,) and parents (n,) from X (n, d) and order (n,).

        Root delta is its largest distance and its parent is -1. Other parents
        precede their children; distance ties choose the earliest density rank.
        Reordering X once avoids copying candidate features at each step.
        """
        sample_count = len(features)
        separation = np.zeros(sample_count)
        parents = np.full(sample_count, -1, dtype=int)
        root = order[0]
        ordered_features = None
        if distance_matrix is None:
            ordered_features = features[order]
            separation[root] = _euclidean_distances(features[root:root + 1], features).max()
        else:
            separation[root] = distance_matrix[root].max()
        for rank in range(1, sample_count):
            index = order[rank]
            candidates = order[:rank]
            if distance_matrix is None:
                distances = _euclidean_distances(features[index:index + 1], ordered_features[:rank])[0]
            else:
                distances = distance_matrix[index, candidates]
            nearest_rank = np.argmin(distances)
            parents[index] = candidates[nearest_rank]
            separation[index] = distances[nearest_rank]
        return separation, parents

    # keep the density root and rank the remaining centers by gamma.
    def _select_centers(self, density: np.ndarray, gamma: np.ndarray, root: int) -> np.ndarray:
        """Return k unique indices from rho/gamma (n,), root first.

        Remaining candidates rank by gamma descending, density descending,
        then input index ascending. This also defines all-zero score behavior.
        """
        indices = np.arange(len(density))
        ranked = np.lexsort((indices, -density, -gamma))
        remaining = ranked[ranked != root]
        return np.concatenate(([root], remaining[:self.n_clusters - 1]))

    # seed center labels and propagate all other labels through their parents.
    def _assign_labels(self, order: np.ndarray, parents: np.ndarray, centers: np.ndarray) -> np.ndarray:
        """Return labels (n,) using order/parents (n,) and centers (k,).

        Center order defines labels 0 through k-1. An unresolved parent raises
        RuntimeError instead of hiding a broken propagation chain.
        """
        labels = np.full(len(order), -1, dtype=int)
        labels[centers] = np.arange(len(centers))
        for index in order:
            if labels[index] != -1:
                continue
            parent = parents[index]
            if parent < 0 or parent >= len(labels) or labels[parent] < 0:
                raise RuntimeError("DPC propagation encountered an unresolved parent.")
            labels[index] = labels[parent]
        return labels

    # run all steps and publish the result only after a successful fit.
    def fit(self, X: np.ndarray) -> "DPC":
        """Fit finite X (n, d), store diagnostics in result_, and return self.

        Requires n >= k. Clears old results before validation, including failed
        fits. All samples receive a cluster; halo detection is omitted.
        Distances stay local to fit and are never retained in metadata.
        """
        self.result_ = None
        features = validate_features(X)
        sample_count = len(features)
        if self.n_clusters > sample_count:
            raise ValueError("n_clusters cannot exceed sample count.")
        distance_matrix = None
        if self.distance_mode == "full":
            distance_matrix = compute_distance_matrix(features)
        density = self._compute_density(features, distance_matrix)
        order = np.lexsort((np.arange(sample_count), -density))
        separation, parents = self._compute_separation(features, order, distance_matrix)
        with np.errstate(over="ignore", invalid="ignore"):
            gamma = density * separation
        if not np.isfinite(gamma).all():
            raise ValueError("DPC scores overflow; rescale the input features.")
        root = int(order[0])
        centers = self._select_centers(density, gamma, root)
        labels = self._assign_labels(order, parents, centers)
        metadata = {
            "center_indices": centers.tolist(),
            "rho": density.tolist(),
            "delta": separation.tolist(),
            "gamma": gamma.tolist(),
            "parent_indices": parents.tolist(),
            "density_order": order.tolist(),
            "dc": self.dc,
            "n_clusters": self.n_clusters,
            "requested_n_clusters": self.n_clusters,
            "actual_n_clusters": len(centers),
            "root_index": root,
            "density": "cutoff_excludes_self",
            "distance_metric": "euclidean",
            "distance_mode": self.distance_mode,
            "cutoff_policy": "explicit",
            "tie_policy": "density_descending_then_input_index",
            "parent_policy": "nearest_predecessor_in_density_order",
            "parent_distance_tie_policy": "earliest_density_rank",
            "root_parent_sentinel": -1,
            "center_policy": "density_root_then_gamma_descending",
            "center_tie_policy": "density_descending_then_input_index",
            "noise_policy": "assign_all_no_halo",
            "implementation_version": "task04-v1",
        }
        self.result_ = ClusteringResult(labels, features[centers].copy(), metadata)
        return self
