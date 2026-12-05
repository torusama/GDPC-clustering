"""Keep the Machine hypothesis tied to UCI's published boundaries."""

import numpy as np
import pytest

from benchmarks.machine_prp_review import intrinsic_metrics, prp_range_labels, read_hypothesis


def test_ranges_use_published_endpoints_not_sample_quantiles():
    values = [0, 20, 21, 100, 101, 200, 201, 300, 301, 400, 401, 500, 501, 600, 601, 1150]
    assert prp_range_labels(values).tolist() == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7]
    assert prp_range_labels([20]).tolist() == [0]
    for invalid in ([-1], [np.nan], [], [[20]]):
        with pytest.raises(ValueError):
            prp_range_labels(invalid)


def test_changed_raw_source_rejected():
    with pytest.raises(ValueError, match='SHA-256'):
        read_hypothesis(b'unverified raw rows')


def test_internal_scores_report_noise_coverage_and_degenerate_partition():
    X = np.array([[0.], [.1], [1.], [1.1], [99.]])
    labels = np.array([0, 0, 1, 1, -1])
    result = intrinsic_metrics(X, labels)
    assert result['intrinsic_coverage'] == .8
    assert result['silhouette'] == intrinsic_metrics(X[:4], labels[:4])['silhouette']
    empty = intrinsic_metrics(X, np.full(5, -1))
    assert empty['silhouette'] is None
    assert empty['intrinsic_evaluated_samples'] == 0
