"""Fresh measurement setup rejects local runtimes before network or fitting."""
import ast
import json
import os
from pathlib import Path
import sys

import pytest


@pytest.mark.parametrize('path', sorted((Path(__file__).resolve().parents[1] / 'notebooks').glob('*.ipynb')))
def test_fresh_measurements_require_colab_before_setup(path, monkeypatch):
    notebook = json.loads(path.read_text(encoding='utf-8'))
    source = next(''.join(cell['source']) for cell in notebook['cells'] if cell['cell_type'] == 'code')
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'RUN_MODE'
                                                for target in node.targets):
            node.value = ast.copy_location(ast.Constant('run'), node.value)
    monkeypatch.delenv('COLAB_RELEASE_TAG', raising=False)
    monkeypatch.delitem(sys.modules, 'google.colab', raising=False)
    monkeypatch.setattr(os.path, 'isdir', lambda value: False)
    with pytest.raises(RuntimeError, match='Colab'):
        exec(compile(tree, str(path), 'exec'), {})


def test_iris_measurement_cells_save_and_validate_fresh_disabled_results(tmp_path, monkeypatch):
    """Exercise fresh cell logic locally; this is not a Colab measurement receipt."""
    import subprocess
    import sys
    import matplotlib
    from IPython import display

    matplotlib.use('Agg', force=True)
    from matplotlib import pyplot as plt
    monkeypatch.setattr(plt, 'show', lambda: None)
    root = Path(__file__).resolve().parents[1]
    path = root / 'notebooks/04_new_dataset.ipynb'
    notebook = json.loads(path.read_text(encoding='utf-8'))
    monkeypatch.setattr(display, 'display', lambda *args, **kwargs: None)
    namespace = dict(project_root=root, RUN_MODE='run', TRACKING_MODE='disabled',
                     OUTPUT_DIR=str(tmp_path / 'fresh-iris'), os=os, sys=sys,
                     Path=Path, subprocess=subprocess)
    for index in [4, 6, 8, 9, 11, 12, 14]:
        exec(compile(''.join(notebook['cells'][index]['source']), f'{path.name}:cell-{index}', 'exec'), namespace)
    archive = namespace['selected_archive']
    manifest = json.loads((archive / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['tracking_mode'] == 'disabled'
    assert manifest['status'] == 'complete'
    assert len(namespace['saved_predictions']) == 4
    assert len(list((archive / 'predictions').glob('*.json'))) == 4
    assert (archive / 'inputs/iris.npz').is_file()
    assert (archive / 'notebook_run.json').is_file()
    assert (archive / 'analysis.md').is_file()
    assert not archive.with_suffix('.wandb-upload.json').exists()


@pytest.mark.parametrize('name', ['03_ablation_study', '04_new_dataset'])
def test_fresh_protocol_does_not_resolve_historical_archive(name, tmp_path, monkeypatch):
    from IPython import display
    from benchmarks import evidence_selection
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'notebooks' / (name + '.ipynb')).read_text())
    def forbidden(*args, **kwargs):
        raise AssertionError('Fresh mode attempted to read selected historical evidence')
    monkeypatch.setattr(evidence_selection, 'selection', forbidden)
    monkeypatch.setattr(display, 'display', lambda *args, **kw: None)
    source = next(''.join(c['source']) for c in notebook['cells'] if 'source_archive = ' in ''.join(c['source']))
    # The supplied project path contains no results or selection registry.
    namespace = dict(project_root=tmp_path, RUN_MODE='run', TRACKING_MODE='disabled')
    exec(compile(source, name, 'exec'), namespace)
    assert 'saved_manifest' not in namespace
    assert 'source_archive' not in namespace


@pytest.mark.parametrize('name', ['03_ablation_study', '04_new_dataset'])
@pytest.mark.parametrize('setting,value', [('RUN_MODE','invalid'),('TRACKING_MODE','invalid')])
def test_invalid_settings_fail_in_first_cell(name, setting, value):
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'notebooks' / (name + '.ipynb')).read_text())
    source = next(''.join(c['source']) for c in notebook['cells'] if c['cell_type'] == 'code')
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == setting for t in node.targets):
            node.value = ast.copy_location(ast.Constant(value), node.value)
    with pytest.raises(ValueError, match='MODE'):
        exec(compile(tree, name, 'exec'), {})


@pytest.mark.parametrize('name', ['03_ablation_study', '04_new_dataset'])
def test_fresh_measurement_rejects_existing_output_before_fit(name, tmp_path):
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'notebooks' / (name + '.ipynb')).read_text())
    source = next(''.join(c['source']) for c in notebook['cells']
                  if 'selected_archive.exists()' in ''.join(c['source']))
    from datetime import datetime, timezone
    namespace = dict(RUN_MODE='run', OUTPUT_DIR=str(tmp_path), Path=Path,
                     datetime=datetime, timezone=timezone)
    with pytest.raises(FileExistsError):
        exec(compile(source, name, 'exec'), namespace)
