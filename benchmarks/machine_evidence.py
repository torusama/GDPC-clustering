"""Validate the separately labeled Machine hypothesis."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from benchmarks.verify_evidence import require
from benchmarks.machine_prp_review import read_hypothesis
from src.data import preprocess
from src.metrics import evaluate_clustering

def verify_machine(directory):
    """Keep the measured PRP-range hypothesis separate from paper reproduction."""
    directory = Path(directory)
    manifest = json.loads((directory / 'manifest.json').read_text())
    require(manifest['status'] == 'complete' and manifest['paper_label_rule_verified'] is False
            and manifest['main_machine_status'] == 'blocked', 'Machine hypothesis is unfinished or misrepresented')
    frame = pd.read_csv(directory / 'results.csv')
    raw_values, expected_truth = read_hypothesis((directory / 'machine.data').read_bytes())
    expected = {(dimension, algorithm) for dimension in (6, 7)
                for algorithm in ('author_gdpc', 'gdpc', 'dpc', 'kmeans', 'fcm')}
    actual = list(frame[['dimensions', 'algorithm']].itertuples(index=False, name=None))
    require(len(actual) == 10 and set(actual) == expected and frame.status.eq('success').all(),
            'Machine hypothesis has incomplete or duplicate cases')
    truth = np.asarray(json.loads((directory / 'derived_labels.json').read_text())['labels'])
    require(np.array_equal(truth, expected_truth), 'Machine labels do not follow UCI PRP ranges')
    for row in frame.itertuples():
        with np.load(directory / f'input_{row.dimensions}d.npz', allow_pickle=False) as stored:
            X, labels = stored['X'], stored['derived_labels']
        require(np.array_equal(truth, labels), 'Machine hypothesis labels differ between branches')
        columns = list(range(6)) + ([7] if row.dimensions == 7 else [])
        expected_X, _ = preprocess(raw_values[:, columns])
        require(X.shape == expected_X.shape and np.allclose(X, expected_X, atol=1e-14, rtol=0),
                'Machine input includes unexpected fields or preprocessing')
        fingerprint = hashlib.sha256(X.tobytes() + truth.tobytes()).hexdigest()
        prediction = json.loads((directory / 'predictions' / f'{row.dimensions}d_{row.algorithm}.json').read_text())
        require(row.input_fingerprint == fingerprint == prediction['input_fingerprint'], 'Machine input mismatch')
        scores = evaluate_clustering(truth, np.asarray(prediction['labels'], dtype=int))
        require(all(np.isclose(getattr(row, key), value, atol=1e-12, rtol=0) for key, value in scores.items()),
                'Machine saved metrics differ from predictions')
    return {'prediction_sets_verified': 10, 'paper_labels_verified': False}
