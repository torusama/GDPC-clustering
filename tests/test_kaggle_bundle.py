"""Verify upload boundaries and source identity before cloud execution."""

import hashlib
from pathlib import Path
import zipfile
import json
from types import SimpleNamespace

import numpy as np

import pytest

from benchmarks.kaggle_entrypoint import extract_verified_payload
from benchmarks.prepare_kaggle import payload_files
from benchmarks import kaggle_run


def test_payload_is_allowlisted_and_contains_no_environment_or_outputs(tmp_path):
    # Exercise the actual allowlist without depending on ignored developer caches.
    root = tmp_path
    expected = [
        'src/supplemental_experiments.py', 'benchmarks/kaggle_run.py',
        'tests/test_payload.py', 'configs/experiments.json', 'pyproject.toml', 'requirements.txt',
        'benchmarks/legacy_marimo/03_ablation_study.py', 'benchmarks/legacy_marimo/04_new_dataset.py',
        'tmp/task06-research/GDPC_release.py', 'tmp/task06-research/perpy-0.1.14.tar.gz',
        'data/raw/zoo/source', 'data/raw/pendigits/pendigits.tra.json', 'data/raw/letter/source',
    ]
    for filename in expected + ['.env', 'results/private.json', 'tmp/unrelated.txt']:
        path = root / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('fixture')
    files = [path.relative_to(root).as_posix() for path in payload_files(root)]
    assert set(files) == set(expected)
    assert 'tmp/task06-research/GDPC_release.py' in files
    assert 'data/raw/pendigits/pendigits.tra.json' in files
    assert 'src/supplemental_experiments.py' in files
    assert not any(path.startswith(('results/', '.git/', 'data/processed/')) for path in files)
    assert not any(Path(path).name.startswith('.env') or '__pycache__' in path for path in files)
    assert not any(path.startswith('tmp/') and path not in
                   ['tmp/task06-research/GDPC_release.py', 'tmp/task06-research/perpy-0.1.14.tar.gz'] for path in files)


def test_tampered_payload_is_rejected_before_extraction(tmp_path):
    payload = tmp_path/'payload.zip'
    payload.write_bytes(b'tampered')
    with pytest.raises(ValueError, match='SHA-256 mismatch'):
        extract_verified_payload(payload, tmp_path/'project', '0'*64)
    assert not (tmp_path/'project').exists()


def test_archive_cannot_write_outside_project(tmp_path):
    payload = tmp_path/'payload.zip'
    with zipfile.ZipFile(payload, 'w') as archive:
        archive.writestr('../escaped.txt', 'must not write')
    digest = hashlib.sha256(payload.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match='escapes'):
        extract_verified_payload(payload, tmp_path/'project', digest)
    assert not (tmp_path/'escaped.txt').exists()


def test_valid_payload_retains_exact_bytes(tmp_path):
    payload = tmp_path/'payload.zip'
    with zipfile.ZipFile(payload, 'w') as archive:
        archive.writestr('src/demo.py', b'# original bytes\r\n')
    extract_verified_payload(payload, tmp_path/'project', hashlib.sha256(payload.read_bytes()).hexdigest())
    assert (tmp_path/'project/src/demo.py').read_bytes() == b'# original bytes\r\n'


def test_synthetic_roundoff_is_measured_but_larger_changes_rejected(tmp_path, monkeypatch):
    np.savez_compressed(tmp_path/'reference.npz', X=np.array([[0.], [1.]]), y=np.array([0, 1]))
    (tmp_path/'expected-datasets.json').write_text(json.dumps({'two_moons': {
        'options': {}, 'fingerprint': 'local', 'numeric_reference': 'reference.npz'}}))
    data = SimpleNamespace(X=np.array([[1e-16], [1.]]), y=np.array([0, 1]),
                           metadata={'dataset_fingerprint': 'linux'})
    monkeypatch.setattr(kaggle_run, 'load_dataset', lambda *args, **kwargs: data)
    verified = kaggle_run.verify_datasets(tmp_path)['two_moons']
    assert verified['max_abs_feature_difference'] == 1e-16
    assert verified['fingerprint'] == 'linux'
    data.X[0, 0] = .001
    with pytest.raises(ValueError, match='beyond roundoff'):
        kaggle_run.verify_datasets(tmp_path)
