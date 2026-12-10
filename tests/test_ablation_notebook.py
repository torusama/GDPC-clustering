"""Check notebook evidence guards using the real archive, without fitting GDPC."""

from copy import deepcopy
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest

from src.config import get_dataset_config


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'results/kaggle/downloads/03-v1/results/experiment'


@pytest.fixture
def evidence_validator():
    notebook = json.loads((ROOT / 'notebooks/03_ablation_study.ipynb').read_text(encoding='utf-8'))
    cell = next(cell for cell in notebook['cells'] if 'validation' in cell.get('metadata', {}).get('tags', []))
    namespace = dict(np=np, pd=pd, json=json, Path=Path, get_dataset_config=get_dataset_config,
                     expected_ratios=[.3, .5, .7, .9, 1.],
                     quality_metrics=['acc', 'ari', 'nmi', 'homogeneity'])
    exec(compile(''.join(cell['source']), '03_ablation_study.ipynb:validation', 'exec'), namespace)
    return namespace['validate_ablation_archive']


@pytest.fixture
def evidence():
    return (pd.read_csv(ARCHIVE / 'ablation_study.csv'),
            json.loads((ARCHIVE / 'manifest.json').read_text(encoding='utf-8')))


def test_notebook_accepts_complete_historical_evidence(evidence_validator, evidence):
    frame, manifest = evidence
    predictions = evidence_validator(frame, manifest, ARCHIVE)
    assert len(predictions) == 10
    assert len(predictions[('zoo', .7)]['labels']) == 101
    assert len(predictions[('two_moons', .7)]['labels']) == 2000


@pytest.mark.parametrize('change', ['missing', 'duplicate', 'dc', 'fingerprint', 'delta', 'status'])
def test_notebook_rejects_mixed_or_incomplete_evidence(evidence_validator, evidence, change):
    frame, manifest = evidence
    if change == 'missing':
        frame = frame.iloc[:-1]
    elif change == 'duplicate':
        frame.loc[0, 'core_ratio'] = .5
    elif change == 'dc':
        frame.loc[0, 'dc'] = .123
    elif change == 'fingerprint':
        frame.loc[0, 'dataset_fingerprint'] = 'different-matrix'
    elif change == 'delta':
        frame.loc[0, 'ari_delta_from_reference'] = 123
    else:
        manifest = deepcopy(manifest)
        manifest['status'] = 'error'
    with pytest.raises(ValueError):
        evidence_validator(frame, manifest, ARCHIVE)


def test_notebook_rejects_prediction_evidence_outside_archive(evidence_validator, evidence):
    frame, manifest = evidence
    frame.loc[0, 'prediction_ref'] = '../unrelated.json'
    with pytest.raises(ValueError, match='prediction_ref'):
        evidence_validator(frame, manifest, ARCHIVE)


def test_notebook_checks_saved_grouping_not_only_csv(evidence_validator, evidence, tmp_path):
    frame, manifest = evidence
    archive = tmp_path / 'archive'
    shutil.copytree(ARCHIVE, archive)
    path = archive / 'predictions/zoo_gdpc_0.5.json'
    prediction = json.loads(path.read_text(encoding='utf-8'))
    prediction['metadata']['group_densities'][0] += 1
    path.write_text(json.dumps(prediction), encoding='utf-8')
    with pytest.raises(ValueError, match='grouping'):
        evidence_validator(frame, manifest, archive)
