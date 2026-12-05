"""Stable interfaces for independent development of algorithms and datasets."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import numpy as np

NOISE_LABEL = -1


@dataclass
class DatasetBundle:
    """Feature matrix X, evaluation labels y, and provenance metadata."""

    name: str
    X: np.ndarray
    y: Optional[np.ndarray] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate the shared feature/label shape contract."""
        self.X = validate_features(self.X)
        if self.y is not None:
            self.y = np.asarray(self.y)
            if self.y.ndim != 1 or len(self.y) != len(self.X):
                raise ValueError("y must be one-dimensional and aligned with X.")


@dataclass
class ClusteringResult:
    """Output labels, optional centers, and algorithm-specific metadata."""

    labels: np.ndarray
    centers: Optional[np.ndarray] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate that output labels are integer and one-dimensional."""
        self.labels = np.asarray(self.labels)
        if self.labels.ndim != 1 or not np.issubdtype(self.labels.dtype, np.integer):
            raise ValueError("labels must be a one-dimensional integer array.")
        if np.any(self.labels < NOISE_LABEL):
            raise ValueError("Cluster labels must be nonnegative or -1 for noise.")

    @property
    def n_clusters(self) -> int:
        """Return the number of distinct non-noise clusters."""
        return int(len(np.unique(self.labels[self.labels != NOISE_LABEL])))

    @property
    def n_noise(self) -> int:
        """Return the number of samples labeled as noise."""
        return int(np.count_nonzero(self.labels == NOISE_LABEL))


def validate_features(X: np.ndarray) -> np.ndarray:
    """Return a finite numeric 2-D array; reject empty or malformed input."""
    array = np.asarray(X, dtype=float)
    if array.ndim != 2 or min(array.shape) == 0 or not np.isfinite(array).all():
        raise ValueError("X must be a nonempty finite numeric 2-D array.")
    return array


class BaseClusterer(ABC):
    """Common fit API. Implementations must not receive ground-truth labels."""

    def __init__(self) -> None:
        self.result_: Optional[ClusteringResult] = None

    @abstractmethod
    def fit(self, X: np.ndarray) -> "BaseClusterer":
        """Fit on X, populate result_, and return self."""
        raise NotImplementedError

    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        """Fit on X and return one integer label per input sample."""
        self.fit(X)
        result = self.result_
        if result is None or len(result.labels) != len(X):
            raise RuntimeError("fit must produce one label per sample.")
        return result.labels.copy()
