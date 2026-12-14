"""Verify full W&B delivery and failures using actual files and a fake SDK."""
import json
from pathlib import Path
from types import SimpleNamespace
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from src.notebook_evidence import capture_measurement_source, publish_notebook_evidence


@pytest.fixture(params=['03', '04'])
def delivery(request, tmp_path, monkeypatch):
    experiment = request.param
    output, root = tmp_path / 'run', tmp_path / 'repo'
    output.mkdir()
    root.mkdir()
    (root / 'src').mkdir()
    (root / 'src/gdpc.py').write_text('# scientific source\n')
    (root / '.env').write_text('WANDB_API_KEY=never-upload-this-key\n')
    (root / 'requirements-colab.txt').write_text('numpy\n')
    (root / 'pyproject.toml').write_text('[project]\nname="fixture"\n')
    (root / 'notebooks').mkdir()
    notebook_name = '03_ablation_study.ipynb' if experiment == '03' else '04_new_dataset.ipynb'
    (root / 'notebooks' / notebook_name).write_text('{"cells": []}')
    hashes = capture_measurement_source(output, root, notebook_name=notebook_name, config={})
    (output / 'manifest.json').write_text(json.dumps({
        'status': 'complete', 'tracking_mode': 'online',
        'tracking_run_id': 'existing-run', 'experiment_id': experiment,
        'source_sha256': hashes, 'config': {},
    }))
    names = (['ablation_study.csv', 'ablation_study.png', 'ablation_runtime.png', 'ablation_delta.png']
             if experiment == '03' else
             ['new_dataset.csv', 'new_dataset_comparison.png', 'iris_runtime.png', 'iris_pca_comparison.png'])
    for name in names + ['analysis.md', 'notebook_run.json']:
        (output / name).write_text('evidence\n')
    (output / 'predictions').mkdir()
    (output / 'predictions/labels.json').write_text('{"labels": [0, 1]}')
    (output / 'inputs').mkdir()
    np.savez_compressed(output / 'inputs/dataset.npz', X=[[1], [2]], y=[0, 1])
    frame = pd.DataFrame([dict(dataset='zoo' if experiment == '03' else 'iris',
        core_ratio=.7, algorithm='gdpc', acc=.8, ari=.7, n_noise=0, runtime_seconds=.5)])
    events = []
    class Artifact:
        qualified_name = 'team/project/evidence:v0'
        def __init__(self, *args, **kwargs): self.paths = []
        def add_dir(self, directory):
            self.paths.extend(str(p) for p in Path(directory).rglob('*') if p.is_file())
        def add_file(self, filename, **kwargs): self.paths.append(filename)
        def wait(self, **kwargs): events.append('uploaded')
    class Run:
        summary = {}
        url = 'https://wandb.ai/team/project/runs/existing-run'
        def log(self, value): events.append(('log', value))
        def log_artifact(self, value):
            events.append(('artifact', value))
            return value
        def finish(self, **kwargs): events.append(('finish', kwargs))
    def init(**kwargs):
        events.append(('init', kwargs))
        return Run()
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(
        init=init, Artifact=Artifact, Table=lambda **kw: kw, Image=lambda path: path))
    kwargs = dict(project_root=root, notebook_name='03_ablation_study.ipynb' if experiment == '03' else '04_new_dataset.ipynb',
                  project='project', entity='team', publisher_source='# publisher source\n')
    return output, frame, kwargs, events, Artifact


def test_upload_contains_final_figures_inputs_labels_analysis_source_and_zip(delivery):
    output, frame, kwargs, events, _ = delivery
    receipt = publish_notebook_evidence(output, frame, **kwargs)
    init = next(item[1] for item in events if isinstance(item, tuple) and item[0] == 'init')
    assert init['resume'] == 'must' and init['id'] == 'existing-run' and init['mode'] == 'online'
    assert receipt['status'] == 'uploaded' and events.index('uploaded') < len(events) - 1
    artifact = next(item[1] for item in events if isinstance(item, tuple) and item[0] == 'artifact')
    assert any(path.endswith('analysis.md') for path in artifact.paths)
    assert any(path.endswith('inputs/dataset.npz') or path.endswith('inputs\\dataset.npz') for path in artifact.paths)
    assert any(path.endswith('source/src/gdpc.py') or path.endswith('source\\src\\gdpc.py') for path in artifact.paths)
    assert any(path.endswith('.zip') for path in artifact.paths)
    assert not any(Path(path).name == '.env' for path in artifact.paths)
    with ZipFile(output.with_suffix('.zip')) as archive:
        assert 'experiment/analysis.md' in archive.namelist()
        assert 'experiment/predictions/labels.json' in archive.namelist()
        assert not any('never-upload-this-key' in archive.read(name).decode('utf-8', errors='ignore') for name in archive.namelist())


def test_missing_final_analysis_never_starts_upload(delivery):
    output, frame, kwargs, events, _ = delivery
    (output / 'analysis.md').unlink()
    with pytest.raises(FileNotFoundError):
        publish_notebook_evidence(output, frame, **kwargs)
    assert events == []


def test_failed_upload_records_failure_and_can_be_retried_without_fitting(delivery, monkeypatch):
    output, frame, kwargs, events, artifact = delivery
    original = artifact.wait
    monkeypatch.setattr(artifact, 'wait', lambda *args, **kw: (_ for _ in ()).throw(TimeoutError('upload timeout')))
    with pytest.raises(TimeoutError):
        publish_notebook_evidence(output, frame, **kwargs)
    assert json.loads(output.with_suffix('.wandb-upload.json').read_text())['status'] == 'failed'
    monkeypatch.setattr(artifact, 'wait', original)
    assert publish_notebook_evidence(output, frame, **kwargs)['status'] == 'uploaded'


def test_retry_preserves_measurement_source_after_checkout_changes(delivery):
    output, frame, kwargs, events, _ = delivery
    frozen = (output / 'source/src/gdpc.py').read_bytes()
    evidence = {str(p): p.read_bytes() for p in output.rglob('*') if p.is_file()}
    publish_notebook_evidence(output, frame, **kwargs)
    (kwargs['project_root'] / 'src/gdpc.py').write_text('# changed after measurement\n')
    publish_notebook_evidence(output, frame, **kwargs)
    assert (output / 'source/src/gdpc.py').read_bytes() == frozen
    assert all(Path(p).read_bytes() == content for p, content in evidence.items())


@pytest.mark.parametrize('damage', ['changed', 'missing', 'index', 'config'])
def test_invalid_snapshot_fails_before_network_or_overwrite(delivery, damage):
    output, frame, kwargs, events, _ = delivery
    source = output / 'source/src/gdpc.py'
    if damage == 'changed':
        source.write_text('# tampered\n')
    elif damage == 'missing':
        source.unlink()
    elif damage == 'index':
        (output / 'source/snapshot.json').unlink()
    else:
        path = output / 'manifest.json'
        manifest = json.loads(path.read_text())
        manifest['config'] = {'random_state': 999}
        path.write_text(json.dumps(manifest))
    before = {str(p): p.read_bytes() for p in output.rglob('*') if p.is_file()}
    with pytest.raises(ValueError, match='snapshot'):
        publish_notebook_evidence(output, frame, **kwargs)
    assert events == []
    assert all(Path(p).read_bytes() == content for p, content in before.items())
