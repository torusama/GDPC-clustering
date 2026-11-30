import numpy as np
import pytest
from src.data import load_dataset, preprocess, _parse, _download


def test_synthetic_repeat_and_iris(tmp_path):
    args=dict(n_samples=100,noise=.05,cache_dir=tmp_path)
    a,b=load_dataset('two_moons',**args),load_dataset('two_moons',**args)
    np.testing.assert_array_equal(a.X,b.X)
    assert a.metadata['dataset_fingerprint']==b.metadata['dataset_fingerprint']
    assert load_dataset('iris',cache_dir=tmp_path).X.shape==(150,4)


def test_preprocess_and_missing():
    X,meta=preprocess([[1,5],[3,5]])
    np.testing.assert_array_equal(X,[[0,0],[1,0]])
    assert meta['decision_source']=='team'
    with pytest.raises(ValueError): preprocess([[float('nan')]])


def test_blocked_no_network():
    with pytest.raises(ValueError,match='blocked'): load_dataset('machine')
    with pytest.raises(ValueError): load_dataset('two_moons',n_samples=10)


def test_parse_identifier_and_label():
    X,y,_,_=_parse('zoo',b'animal,0,1,2\nother,1,0,3\n')
    np.testing.assert_array_equal(X,[[0,1],[1,0]])
    assert y.tolist()==[2,3]


def test_cache_integrity(tmp_path):
    path=tmp_path/'raw'/'zoo'/'source'
    path.parent.mkdir(parents=True)
    path.write_bytes(b'corrupted')
    with pytest.raises(ValueError,match='cache'): _download('zoo',tmp_path,offline=True)
