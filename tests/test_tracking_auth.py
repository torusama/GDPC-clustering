"""Online tracking must never open an interactive authentication prompt."""
import sys
from types import SimpleNamespace

import pytest

from src.tracking import tracking_run


def test_missing_key_fails_before_wandb_init(monkeypatch):
    monkeypatch.delenv('WANDB_API_KEY', raising=False)
    monkeypatch.setattr('dotenv.dotenv_values', lambda path: {})
    def unexpected_init(**kwargs):
        pytest.fail('wandb.init must not be called without a configured key')
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(init=unexpected_init))
    with pytest.raises(RuntimeError, match='WANDB_API_KEY'):
        with tracking_run('fixture', {}, mode='online'):
            pass


def test_online_key_is_loaded_before_init_and_run_is_finished(monkeypatch):
    import os
    monkeypatch.setenv('WANDB_API_KEY', ' ')
    monkeypatch.setattr('dotenv.dotenv_values', lambda path: {'WANDB_API_KEY': 'fixture-key'})
    calls = []
    run = SimpleNamespace(finish=lambda: calls.append('finished'))
    def init(**kwargs):
        assert os.environ['WANDB_API_KEY'] == 'fixture-key'
        assert kwargs['mode'] == 'online'
        return run
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(init=init))
    with tracking_run('fixture', {}, mode='online') as opened:
        assert opened is run
    assert calls == ['finished']


def test_offline_mode_does_not_require_a_key(monkeypatch):
    monkeypatch.delenv('WANDB_API_KEY', raising=False)
    run = SimpleNamespace(finish=lambda: None)
    monkeypatch.setitem(sys.modules, 'wandb', SimpleNamespace(init=lambda **kwargs: run))
    with tracking_run('fixture', {}, mode='offline') as opened:
        assert opened is run
