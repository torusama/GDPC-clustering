"""Remote handoff never runs code from .env or leaves credentials in a result folder."""
import ast
import json
import os
from pathlib import Path

import pytest


@pytest.fixture(params=['01_clustering_performance.ipynb', '02_runtime_comparison.ipynb',
                        '03_ablation_study.ipynb', '04_new_dataset.ipynb'])
def bridge_loader(request, tmp_path):
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'notebooks' / request.param).read_text(encoding='utf-8'))
    source = next(''.join(cell['source']) for cell in notebook['cells']
                  if 'def load_vscode_wandb_environment' in ''.join(cell['source']))
    function = next(node for node in ast.parse(source).body
                    if isinstance(node, ast.FunctionDef) and node.name == 'load_vscode_wandb_environment')
    namespace = {'os': os, 'project_root': tmp_path}
    exec(compile(ast.Module(body=[function], type_ignores=[]), request.param, 'exec'), namespace)
    return namespace[function.name]


def test_transfer_loads_env_and_deletes_credentials(bridge_loader, tmp_path, monkeypatch, capsys):
    token = 'a' * 32
    transfer = tmp_path / f'.gdpc-wandb-{token}.json'
    transfer.write_text(json.dumps({'request': token, 'environment': {
        'WANDB_API_KEY': 'fixture-key', 'WANDB_ENTITY': 'fixture-entity'}}))
    monkeypatch.setenv('WANDB_API_KEY', 'old-key')
    monkeypatch.delenv('WANDB_ENTITY', raising=False)
    assert bridge_loader(token, timeout=0, directory=tmp_path)
    assert os.environ['WANDB_API_KEY'] == 'fixture-key'
    assert os.environ['WANDB_ENTITY'] == 'fixture-entity'
    assert not transfer.exists()
    assert 'fixture-key' not in capsys.readouterr().out


@pytest.mark.parametrize('problem', ['wrong-request', 'unrelated-password', 'malformed', 'no-key', 'too-large'])
def test_invalid_payload_does_not_set_env_and_is_deleted(bridge_loader, tmp_path, monkeypatch, problem):
    token = 'b' * 32
    transfer = tmp_path / f'.gdpc-wandb-{token}.json'
    payload = {'request': token, 'environment': {'WANDB_API_KEY': 'fixture-key'}}
    if problem == 'wrong-request':
        payload['request'] = 'c' * 32
    elif problem == 'unrelated-password':
        payload['environment']['PASSWORD'] = 'never-transfer'
    elif problem == 'no-key':
        payload['environment'] = {'WANDB_PROJECT': 'project'}
    transfer.write_text('broken-json' if problem == 'malformed' else
                        'x' * (8 * 1024 * 1024 + 1) if problem == 'too-large' else json.dumps(payload))
    monkeypatch.setenv('WANDB_API_KEY', 'previous-key')
    with pytest.raises(ValueError):
        bridge_loader(token, timeout=0, directory=tmp_path)
    assert os.environ['WANDB_API_KEY'] == 'previous-key'
    assert not transfer.exists()


def test_missing_bridge_or_local_kernel_leaves_existing_environment(bridge_loader, tmp_path, monkeypatch):
    monkeypatch.setenv('WANDB_API_KEY', 'existing-key')
    assert bridge_loader(None, timeout=0, directory=tmp_path) is False
    assert bridge_loader('a' * 32, timeout=0, directory=tmp_path) is False
    assert os.environ['WANDB_API_KEY'] == 'existing-key'


def test_local_source_is_installed_before_environment_is_accepted(bridge_loader, tmp_path, monkeypatch):
    import base64
    token = 'c' * 32
    content = b'# exact local source snapshot\n'
    transfer = tmp_path / f'.gdpc-wandb-{token}.json'
    transfer.write_text(json.dumps({'request': token, 'environment': {'WANDB_API_KEY': 'fixture-key'},
        'source_files': {'src/gdpc.py': base64.b64encode(content).decode('ascii')}}))
    monkeypatch.delenv('WANDB_API_KEY', raising=False)
    assert bridge_loader(token, timeout=0, directory=tmp_path)
    assert (tmp_path / 'src/gdpc.py').read_bytes() == content
    assert os.environ['WANDB_API_KEY'] == 'fixture-key'
    assert not transfer.exists()


@pytest.mark.parametrize('name', ['../.env', 'src/../../.env', '.env'])
def test_source_handoff_cannot_write_secrets_or_escape_checkout(bridge_loader, tmp_path, monkeypatch, name):
    token = 'd' * 32
    transfer = tmp_path / f'.gdpc-wandb-{token}.json'
    transfer.write_text(json.dumps({'request': token, 'environment': {'WANDB_API_KEY': 'fixture-key'},
                                    'source_files': {name: 'Zml4dHVyZQ=='}}))
    monkeypatch.setenv('WANDB_API_KEY', 'previous-key')
    with pytest.raises(ValueError, match='source path'):
        bridge_loader(token, timeout=0, directory=tmp_path)
    assert os.environ['WANDB_API_KEY'] == 'previous-key'
    assert not transfer.exists()
