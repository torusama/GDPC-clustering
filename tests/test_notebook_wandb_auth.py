"""Authentication uses .env/Secrets without interactive W&B prompts or real keys."""
import ast
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

from dotenv import dotenv_values
import pytest


@pytest.fixture(params=['01_clustering_performance.ipynb', '02_runtime_comparison.ipynb',
                        '03_ablation_study.ipynb', '04_new_dataset.ipynb'])
def login_helper(request, tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    notebook = json.loads((root / 'notebooks' / request.param).read_text(encoding='utf-8'))
    setup = next(''.join(c['source']) for c in notebook['cells']
                 if c['cell_type'] == 'code' and 'def authenticate_wandb_from_environment' in ''.join(c['source']))
    functions = [node for node in ast.parse(setup).body if isinstance(node, ast.FunctionDef)]
    import os
    namespace = {'os': os, 'dotenv_values': dotenv_values, 'project_root': tmp_path, 'IN_COLAB': False}
    exec(compile(ast.Module(body=functions, type_ignores=[]), request.param, 'exec'), namespace)
    monkeypatch.delenv('WANDB_API_KEY', raising=False)
    calls = []
    def login(*, key, host, verify, timeout, prompt=True):
        calls.append(dict(key=key, host=host, verify=verify, timeout=timeout, prompt=prompt))
        return True
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(login=login))
    return namespace, tmp_path, calls


def test_env_key_is_passed_explicitly_without_prompt(login_helper, monkeypatch):
    namespace, directory, calls = login_helper
    (directory / '.env').write_text('WANDB_API_KEY=fixture-key\n')
    monkeypatch.setenv('WANDB_API_KEY', ' ')
    namespace['authenticate_wandb_from_environment']('https://api.wandb.ai')
    assert calls == [dict(key='fixture-key', host='https://api.wandb.ai', verify=True, timeout=20, prompt=False)]


def test_explicit_nonempty_kernel_key_has_priority(login_helper, monkeypatch):
    namespace, directory, calls = login_helper
    (directory / '.env').write_text('WANDB_API_KEY=file-fixture\n')
    monkeypatch.setenv('WANDB_API_KEY', 'kernel-fixture')
    namespace['authenticate_wandb_from_environment']('https://api.wandb.ai')
    assert calls[0]['key'] == 'kernel-fixture'


def test_missing_key_reports_env_location_before_calling_wandb(login_helper):
    namespace, directory, calls = login_helper
    with pytest.raises(RuntimeError, match='WANDB_API_KEY') as result:
        namespace['authenticate_wandb_from_environment']('https://api.wandb.ai')
    assert str(directory / '.env') in str(result.value)
    assert calls == []


def test_colab_secret_is_used_without_pasting_key(login_helper, monkeypatch):
    namespace, directory, calls = login_helper
    namespace['IN_COLAB'] = True
    google = ModuleType('google')
    google.__path__ = []
    colab = ModuleType('google.colab')
    colab.userdata = SimpleNamespace(get=lambda name: 'colab-fixture-key' if name == 'WANDB_API_KEY' else None)
    monkeypatch.setitem(sys.modules, 'google', google)
    monkeypatch.setitem(sys.modules, 'google.colab', colab)
    namespace['authenticate_wandb_from_environment']('https://api.wandb.ai')
    assert calls[0]['key'] == 'colab-fixture-key'
    assert calls[0]['prompt'] is False


def test_failed_login_does_not_proceed_as_authenticated(login_helper, monkeypatch):
    namespace, directory, calls = login_helper
    monkeypatch.setenv('WANDB_API_KEY', 'fixture-key')
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(login=lambda **kwargs: False))
    with pytest.raises(RuntimeError, match='authentication failed'):
        namespace['authenticate_wandb_from_environment']('https://api.wandb.ai')
