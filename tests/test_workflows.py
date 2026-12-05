import numpy as np
import pandas as pd
import pytest
from src import experiment_workflows as workflow
from src.contracts import DatasetBundle


def test_blocked_full_and_partial(monkeypatch,tmp_path):
    config={'datasets':['blocked'],'algorithms':['gdpc','dpc','kmeans','fcm']}
    monkeypatch.setattr(workflow,'get_experiment_config',lambda _:config)
    def blocked(name, **options):raise ValueError('unresolved source')
    monkeypatch.setattr(workflow,'load_dataset',blocked)
    with pytest.raises(ValueError,match='blocked'):
        workflow.run_experiment('01',output_dir=tmp_path)
    frame=workflow.run_experiment('01',allow_partial=True,output_dir=tmp_path)
    assert len(frame)==4 and set(frame.status)=={'blocked'}
    assert 'runtime_seconds' not in frame


def test_same_fingerprint_and_measured_results(monkeypatch,tmp_path):
    config={'datasets':['demo'],'algorithms':['gdpc','dpc','kmeans','fcm']}
    monkeypatch.setattr(workflow,'get_experiment_config',lambda _:config)
    monkeypatch.setattr(workflow,'get_dataset_config',lambda _: {'paper_gdpc_dc':.2})
    data=DatasetBundle('demo',np.array([[0.],[.01],[1.],[1.01]]),np.array([0,0,1,1]),{'dataset_fingerprint':'fixed','paper_match_status':'test'})
    monkeypatch.setattr(workflow,'load_dataset',lambda _, **options:data)
    frame=workflow.run_experiment('01',output_dir=tmp_path)
    assert len(frame)==4 and set(frame.status)=={'success'}
    assert set(frame.dataset_fingerprint)=={'fixed'}
    assert (frame.runtime_seconds>0).all()
    assert (tmp_path/'clustering_comparison.csv').is_file()
