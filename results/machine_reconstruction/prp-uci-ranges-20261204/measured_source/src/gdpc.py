"""Ordered grouping density peaks, independently implemented from the paper."""
import math
import numpy as np
from scipy.spatial.distance import cdist
from .contracts import BaseClusterer, ClusteringResult, validate_features


class GDPC(BaseClusterer):
    """Grouping DPC with deterministic first-match and boundary rules."""
    def __init__(self, dc: float, core_ratio: float = .7):
        super().__init__()
        if not np.isfinite(dc) or dc <= 0 or not np.isfinite(core_ratio) or not 0 < core_ratio <= 1:
            raise ValueError('dc must be finite positive; core_ratio must be in (0,1].')
        self.dc, self.core_ratio = float(dc), float(core_ratio)

    # group samples and propagate labels using the documented core and boundary rules.
    def fit(self, X):
        """Group samples, expand core clusters, then label boundary groups."""
        self.result_ = None
        X = validate_features(X)
        groups, keys = [], []
        group_ids = np.empty(len(X), dtype=int)
        for i, x in enumerate(X):
            candidates = np.flatnonzero(np.linalg.norm(X[keys] - x, axis=1) < self.dc) if keys else []
            if len(candidates):
                g = int(candidates[0])
                groups[g].append(i)
            else:
                g = len(groups)
                groups.append([i])
                keys.append(i)
            group_ids[i] = g
        density = np.array([len(g)-1 for g in groups])
        positive = sorted(density[density > 0], reverse=True)
        threshold = int(positive[math.ceil(self.core_ratio*len(positive))-1]) if positive else None
        core = sorted(np.flatnonzero(density >= threshold), key=lambda g: (-density[g], g)) if threshold is not None else []
        boundary = [g for g in range(len(groups)) if g not in set(core)]
        remaining = core.copy()
        clusters, centers = [], []
        group_labels = np.full(len(groups), -1, dtype=int)
        while remaining:
            added = False
            assigned_samples = np.asarray([sample for members in clusters for sample in members], dtype=int)
            assigned_features = X[assigned_samples]
            assigned_labels = group_labels[group_ids[assigned_samples]]
            for g in remaining:
                distances = cdist(X[keys[g]:keys[g]+1], assigned_features)[0]
                eligible_labels = assigned_labels[distances <= 2*self.dc]
                if len(eligible_labels):
                    label = int(eligible_labels.min())
                    clusters[label].extend(groups[g])
                    group_labels[g] = label
                    remaining.remove(g)
                    added = True
                if added:
                    break
            if not added:
                g = remaining.pop(0)
                group_labels[g] = len(clusters)
                centers.append(keys[g])
                clusters.append(groups[g].copy())
        # batch the same core distances while preserving the first eligible cluster.
        core_samples = np.asarray([sample for members in clusters for sample in members], dtype=int)
        core_features = X[core_samples]
        core_labels = group_labels[group_ids[core_samples]]
        for g in boundary:
            distances = cdist(X[keys[g]:keys[g]+1], core_features)[0]
            eligible_labels = core_labels[distances < 2*self.dc]
            if len(eligible_labels):
                group_labels[g] = int(eligible_labels.min())
            if group_labels[g] == -1 and density[g] > 0 and centers:
                group_labels[g] = int(np.argmin(np.linalg.norm(X[centers]-X[keys[g]], axis=1)))
        self.result_ = ClusteringResult(group_labels[group_ids], X[centers].copy(), {
            'center_indices': centers, 'group_ids': group_ids.tolist(), 'key_indices': keys,
            'group_densities': density.tolist(), 'density_threshold': threshold,
            'core_group_ids': [int(g) for g in core], 'boundary_group_ids': boundary,
            'n_core_groups': len(core), 'n_boundary_groups': len(boundary),
            'dc': self.dc, 'core_ratio': self.core_ratio,
            'tie_policy': 'first_created_group_or_cluster',
        })
        return self
