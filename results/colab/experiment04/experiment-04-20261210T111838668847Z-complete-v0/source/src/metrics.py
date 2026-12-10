"""Clustering metrics with explicit full-sample noise handling."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, homogeneity_score


def evaluate_clustering(y_true, y_pred):
    """Noise counts as wrong for ACC and a separate group for other metrics."""
    a, b = np.asarray(y_true), np.asarray(y_pred)
    if a.ndim != 1 or b.ndim != 1 or not len(a) or len(a) != len(b):
        raise ValueError('Labels must be nonempty aligned vectors.')
    if any(v is None or (isinstance(v, (float, np.floating)) and not np.isfinite(v)) for v in a) or np.any(a == -1):
        raise ValueError('Ground truth cannot contain missing labels or -1.')
    if not np.issubdtype(b.dtype, np.integer) or np.any(b < -1):
        raise ValueError('Predictions must be integer labels >= -1.')
    _, truth = np.unique(a, return_inverse=True)
    mask = b != -1
    correct = 0
    if mask.any():
        _, pred = np.unique(b[mask], return_inverse=True)
        counts = np.zeros((truth.max()+1, pred.max()+1), dtype=int)
        np.add.at(counts, (truth[mask], pred), 1)
        rows, cols = linear_sum_assignment(counts, maximize=True)
        correct = counts[rows, cols].sum()
    return {'acc': float(correct/len(a)), 'ari': float(adjusted_rand_score(truth,b)),
            'nmi': float(normalized_mutual_info_score(truth,b,average_method='arithmetic')),
            'homogeneity': float(homogeneity_score(truth,b))}


def relative_error(reproduced, original):
    """Absolute relative percentage, undefined for a zero reference."""
    if not np.isfinite(reproduced) or not np.isfinite(original):
        raise ValueError('Values must be finite.')
    return None if original == 0 else float(abs(reproduced-original)/abs(original)*100)
