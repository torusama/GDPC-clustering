"""Check the Iris notebook against saved evidence without fitting models."""

import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest

from src.data import load_dataset
from src.metrics import evaluate_clustering
from src.supplemental_experiments import feature_distance_cutoff


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'results/kaggle/downloads/04-v1/results/experiment'


@pytest.fixture(scope='module')
def iris_data():
    return load_dataset('iris', offline=True, preprocessing='minmax')


@pytest.fixture
def evidence_validator():
    notebook = json.loads((ROOT / 'notebooks/04_new_dataset.ipynb').read_text(encoding='utf-8'))
    cell = next(cell for cell in notebook['cells'] if 'validation' in cell.get('metadata', {}).get('tags', []))
    namespace = dict(np=np, pd=pd, json=json, Path=Path,
                     algorithms=['gdpc', 'dpc', 'kmeans', 'fcm'],
                     quality_metrics=['acc', 'ari', 'nmi', 'homogeneity'],
                     evaluate_clustering=evaluate_clustering, feature_distance_cutoff=feature_distance_cutoff)
    exec(compile(''.join(cell['source']), '04_new_dataset.ipynb:validation', 'exec'), namespace)
    return namespace['validate_iris_archive']


@pytest.fixture
def evidence():
    return (pd.read_csv(ARCHIVE / 'new_dataset.csv'),
            json.loads((ARCHIVE / 'manifest.json').read_text(encoding='utf-8')))


def test_notebook_recomputes_all_metrics_from_saved_predictions(evidence_validator, evidence, iris_data):
    frame, manifest = evidence
    predictions = evidence_validator(frame, manifest, ARCHIVE, iris_data)
    assert set(predictions) == {'gdpc', 'dpc', 'kmeans', 'fcm'}
    assert all(labels.shape == (150,) for labels in predictions.values())


@pytest.mark.parametrize('change', ['missing', 'duplicate', 'dc', 'fingerprint', 'pca_input',
                                  'metric', 'known_k', 'seed', 'cutoff_policy'])
def test_notebook_rejects_wrong_experiment_conditions(evidence_validator, evidence, iris_data, change):
    frame, manifest = evidence
    if change == 'missing':
        frame = frame.iloc[:-1]
    elif change == 'duplicate':
        frame.loc[0, 'algorithm'] = 'dpc'
    elif change == 'dc':
        frame.loc[0, 'dc'] = .3
    elif change == 'fingerprint':
        frame.loc[0, 'dataset_fingerprint'] = 'another-matrix'
    elif change == 'pca_input':
        frame['n_features'] = 2
    elif change == 'metric':
        frame.loc[0, 'ari'] = 0
    elif change == 'known_k':
        frame.loc[0, 'known_k'] = 3
    elif change == 'seed':
        frame.loc[1, 'seed'] += 1
    else:
        manifest['config']['gdpc_dc_quantile'] = .5
    with pytest.raises(ValueError):
        evidence_validator(frame, manifest, ARCHIVE, iris_data)


def test_notebook_checks_saved_labels_not_only_csv(evidence_validator, evidence, iris_data, tmp_path):
    frame, manifest = evidence
    archive = tmp_path / 'archive'
    shutil.copytree(ARCHIVE, archive)
    path = archive / frame.iloc[0].prediction_ref
    prediction = json.loads(path.read_text(encoding='utf-8'))
    prediction['labels'][0] = -1
    path.write_text(json.dumps(prediction), encoding='utf-8')
    with pytest.raises(ValueError):
        evidence_validator(frame, manifest, archive, iris_data)


def test_notebook_rejects_external_prediction_paths(evidence_validator, evidence, iris_data):
    frame, manifest = evidence
    frame.loc[0, 'prediction_ref'] = '../other-run.json'
    with pytest.raises(ValueError, match='prediction_ref'):
        evidence_validator(frame, manifest, ARCHIVE, iris_data)
