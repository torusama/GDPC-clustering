"""Evidence tests for extended author runs and evaluation-only sensitivity."""

import json

import numpy as np
import pandas as pd
import pytest

from benchmarks import author_batch, author_reference, refresh_author_comparison
from benchmarks.finish_author_review import completed_result
from src.contracts import DatasetBundle
from src.metrics import evaluate_clustering


# keep adequate dataset budgets relative to the published GDPC runtime scale.
def test_extended_budgets_follow_dataset_scale():
    assert author_batch.LIMITS['segment'] > 1046.281
    assert author_batch.LIMITS['pendigits'] > 3595.974
    assert author_batch.LIMITS['letter'] >= author_batch.LIMITS['pendigits']


# prove resume does not invoke a worker or overwrite a previously saved result.
def test_batch_preserves_existing_result(tmp_path,monkeypatch):
    output=tmp_path/'output'
    output.mkdir()
    result=output/'segment.json'
    original=b'{"dataset":"segment","status":"success","ari":0.5}'
    result.write_bytes(original)
    monkeypatch.setattr('sys.argv',['author_batch','--output',str(output),'--previous',str(tmp_path/'absent'),'--datasets','segment'])

    # reject any worker launch when a result already exists.
    def unexpected_launch(*args,**kwargs):
        raise AssertionError('An existing measured result must not be rerun.')

    monkeypatch.setattr(author_batch.subprocess,'Popen',unexpected_launch)
    author_batch.main()
    assert result.read_bytes()==original


# separate the measured effect of sentinel evaluation from other algorithm changes.
def test_noise_counterfactual_preserves_original_labels(tmp_path,monkeypatch):
    truth=np.array([0,0,1,1])
    labels=[0,0,1,2]
    original={'status':'success','dataset_fingerprint':'fixed','labels':labels,'center_indices':[0,2]}
    original.update(evaluate_clustering(truth,labels))
    file=tmp_path/'demo.json'
    file.write_text(json.dumps(original),encoding='utf-8')
    bytes_before=file.read_bytes()
    bundle=DatasetBundle('demo',np.array([[0.],[.1],[1.],[1.1]]),truth,{'dataset_fingerprint':'fixed'})
    monkeypatch.setattr(refresh_author_comparison,'load_dataset',lambda *args,**kwargs:bundle)
    frame=pd.DataFrame([dict(dataset='demo',algorithm='gdpc')])
    audit=refresh_author_comparison.audit_discrepancies(frame,tmp_path)
    assert set(audit.sentinel_count)=={1}
    assert audit.loc[audit.metric=='acc','original_author_metric'].iloc[0]==.75
    assert audit.loc[audit.metric=='acc','sentinel_to_noise_counterfactual'].iloc[0]==.75
    assert audit.loc[audit.metric=='ari','difference_from_evaluation_policy'].iloc[0]==0
    assert file.read_bytes()==bytes_before


# prevent the finalizer from consuming a partial or nonterminal result file.
def test_finalizer_waits_for_complete_json(tmp_path):
    path=tmp_path/'result.json'
    assert not completed_result(path)
    path.write_text('{"status":',encoding='utf-8')
    assert not completed_result(path)
    path.write_text('{"status":"running"}',encoding='utf-8')
    assert not completed_result(path)
    path.write_text('{"status":"success"}',encoding='utf-8')
    assert completed_result(path)


# refuse to use author metrics when the saved labels fail an independent check.
def test_corrupt_author_metrics_rejected(tmp_path,monkeypatch):
    original={'status':'success','dataset_fingerprint':'fixed','labels':[0,0,1,1],
              'center_indices':[0,2],'acc':0,'ari':1,'nmi':1,'homogeneity':1}
    (tmp_path/'demo.json').write_text(json.dumps(original),encoding='utf-8')
    bundle=DatasetBundle('demo',np.arange(4).reshape(4,1),np.array([0,0,1,1]),{'dataset_fingerprint':'fixed'})
    monkeypatch.setattr(refresh_author_comparison,'load_dataset',lambda *args,**kwargs:bundle)
    with pytest.raises(ValueError,match='metric'):
        refresh_author_comparison.audit_discrepancies(pd.DataFrame([dict(dataset='demo',algorithm='gdpc')]),tmp_path)
