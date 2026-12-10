"""Shared execution interface for the four experiment owners."""

from time import perf_counter
from typing import Any, Dict
from .contracts import BaseClusterer, DatasetBundle
from . import metrics


def run_clustering(model: BaseClusterer, dataset: DatasetBundle) -> Dict[str, Any]:
    """Time fitting and evaluate the labels separately from the timed region.

    Args:
        model: Configured clustering estimator.
        dataset: Preprocessed features and evaluation labels.
    Returns:
        Numeric results, including elapsed seconds and cluster/noise counts.
    """
    start = perf_counter()
    labels = model.fit_predict(dataset.X)
    elapsed = perf_counter() - start
    result = model.result_
    if result is None:
        raise RuntimeError("Missing clustering result.")
    record = {"dataset": dataset.name, "algorithm": type(model).__name__, "runtime_seconds": elapsed, "n_clusters": result.n_clusters, "n_noise": result.n_noise}
    if dataset.y is not None:
        record.update(metrics.evaluate_clustering(dataset.y, labels))
    return record
