"""Offline checks for merged UCI partitions and documented data deviations."""

import hashlib
import json

import numpy as np
import pytest

from src import data as module
from src.data import SEGMENT_COLUMNS, _download, _load_partitions, load_dataset


# build a tiny Segment split with the exact official header and column order.
def segment_bytes(rows):
    header = 'description\n\n' + ','.join(SEGMENT_COLUMNS).upper() + '\n\n\n'
    return (header + '\n'.join(','.join(map(str, row)) for row in rows) + '\n').encode()


# combine both partitions and retain duplicate rows while dropping only a constant.
def test_segment_merge_constant_and_order(monkeypatch):
    first = ['BRICK'] + list(range(19))
    first[3] = 9
    second = ['SKY'] + list(range(1, 20))
    second[3] = 9
    splits = {'segmentation.data': segment_bytes([first]),
              'segmentation.test': segment_bytes([second, first])}
    monkeypatch.setitem(module.PARTITIONS, 'segment', [('segmentation.data', 1), ('segmentation.test', 2)])

    # return synthetic source bytes with independently calculated hashes.
    def download(name, cache_dir, offline, part=None):
        raw = splits[part]
        return raw, {'filename': part, 'sha256': hashlib.sha256(raw).hexdigest(), 'source_url': part}

    monkeypatch.setattr(module, '_download', download)
    X, y, columns, target, metadata = _load_partitions('segment', 'unused', True)
    assert X.shape == (3, 18)
    assert y.tolist() == ['BRICK', 'SKY', 'BRICK']
    np.testing.assert_array_equal(X[0], X[2])
    assert 'region-pixel-count' not in columns
    assert metadata['region_pixel_count'] == {'unique_values': [9.0], 'counts': [3], 'min': 9.0, 'max': 9.0, 'variance': 0.0}
    assert metadata['rows_removed'] == 0
    full = _load_partitions('segment', 'unused', True, drop_constant=False)[0]
    np.testing.assert_array_equal(np.delete(full, 2, axis=1), X)


# reject a Segment column that is no longer constant instead of silently dropping it.
def test_segment_nonconstant_rejected(monkeypatch):
    monkeypatch.setitem(module.PARTITIONS, 'segment', [('segmentation.data', 2)])
    first = ['A'] + [1] * 19
    second = ['B'] + [2] * 19

    # supply two rows with a varying region-pixel-count column.
    def download(*args, **kwargs):
        return segment_bytes([first, second]), {'filename': 'test'}

    monkeypatch.setattr(module, '_download', download)
    with pytest.raises(ValueError, match='not constant'):
        _load_partitions('segment', 'unused', True)


# ensure Pendigits contains train followed by test and retains the original target.
def test_pendigits_merge(monkeypatch):
    monkeypatch.setitem(module.PARTITIONS, 'pendigits', [('pendigits.tra', 1), ('pendigits.tes', 1)])

    # distinguish the two partitions without relying on any true-label selection.
    def download(name, cache_dir, offline, part=None):
        value = 1 if part.endswith('.tra') else 2
        raw = (','.join(map(str, [value] * 16 + [value + 3])) + '\n').encode()
        return raw, {'filename': part}

    monkeypatch.setattr(module, '_download', download)
    X, y, columns, target, metadata = _load_partitions('pendigits', 'unused', True)
    assert X.shape == (2, 16)
    assert y.tolist() == [4, 5]
    assert X[:, 0].tolist() == [1, 2]
    assert metadata['row_order'] == 'train_then_test_original_order'


# exclude Sequence Name and preserve Letter labels in their actual first column.
def test_ecoli_and_letter_label_columns():
    X, labels, _, _ = module._parse('ecoli', b'protein_1 1 2 3 4 5 6 7 cp\n')
    assert X.tolist() == [[1, 2, 3, 4, 5, 6, 7]]
    assert labels.tolist() == ['cp']
    X, labels, _, _ = module._parse('letter', b'A,1,2,3\nB,4,5,6\n')
    assert X.tolist() == [[1, 2, 3], [4, 5, 6]]
    assert labels.tolist() == ['A', 'B']


# verify each partition cache separately without requesting network access.
def test_partition_cache_hash(tmp_path):
    raw = b'original bytes'
    path = tmp_path / 'raw' / 'pendigits' / 'pendigits.tes'
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    manifest = {'sha256': hashlib.sha256(raw).hexdigest(), 'filename': path.name}
    (path.parent / (path.name + '.json')).write_text(json.dumps(manifest), encoding='utf-8')
    assert _download('pendigits', tmp_path, True, part='pendigits.tes')[0] == raw
    path.write_bytes(b'tampered')
    with pytest.raises(ValueError, match='cache'):
        _download('pendigits', tmp_path, True, part='pendigits.tes')


# retain the distinction between source verification and paper compatibility.
def test_registry_statuses():
    from src.config import get_dataset_config
    assert get_dataset_config('ecoli')['paper_match_status'] == 'reproduction_with_deviation'
    assert get_dataset_config('segment')['expected_shape']['n_samples'] == 2310
    assert get_dataset_config('letter')['paper_match_status'] == 'hypothesis_validation'
    assert get_dataset_config('letter')['reference_dataset'] == 'pendigits'
    with pytest.raises(ValueError, match='blocked'):
        load_dataset('machine')


# validate source schema before parsing a partition into numerical features.
def test_segment_schema_rejected(monkeypatch):
    monkeypatch.setitem(module.PARTITIONS, 'segment', [('segmentation.data', 1)])

    # supply a damaged header that must not be silently accepted.
    def download(*args, **kwargs):
        return b'wrong-header\n', {'filename': 'segmentation.data'}

    monkeypatch.setattr(module, '_download', download)
    with pytest.raises(ValueError, match='header'):
        _load_partitions('segment', 'unused', True)


# reject truncated partitions instead of reporting sampled data as a full run.
def test_partition_count_rejected(monkeypatch):
    monkeypatch.setitem(module.PARTITIONS, 'pendigits', [('pendigits.tra', 3)])

    # return one row even though this partition requires three.
    def download(*args, **kwargs):
        return (','.join(['0'] * 17)+'\n').encode(), {'filename':'pendigits.tra'}

    monkeypatch.setattr(module, '_download', download)
    with pytest.raises(ValueError, match='shape'):
        _load_partitions('pendigits', 'unused', True)


# verify that modifying evaluation labels cannot alter the feature matrix.
def test_no_label_leakage_into_features(monkeypatch, tmp_path):
    from src.config import get_dataset_config
    config = get_dataset_config('ecoli')
    config['expected_shape'] = {'n_samples':2, 'n_features':7, 'n_classes':2}
    monkeypatch.setattr(module, 'get_dataset_config', lambda name:config)
    current = ['a']

    # preserve numeric attributes while changing only the last label column.
    def download(*args, **kwargs):
        text = f'ID0 0 1 2 3 4 5 6 {current[0]}\nID1 1 2 3 4 5 6 7 b\n'
        return text.encode(), {'source_url':'https://example.test/ecoli.data', 'filename':'ecoli.data'}

    monkeypatch.setattr(module, '_download', download)
    first = load_dataset('ecoli',cache_dir=tmp_path)
    current[0] = 'different_label'
    second = load_dataset('ecoli',cache_dir=tmp_path)
    np.testing.assert_array_equal(first.X,second.X)
    assert not np.array_equal(first.y, second.y)
    assert first.metadata['dropped_columns'] == ['Sequence Name']


# reject a modified processed cache even when the raw source remains valid.
def test_processed_cache_integrity(tmp_path):
    data = load_dataset('iris',cache_dir=tmp_path)
    path = tmp_path/'processed'/'iris'/(data.metadata['dataset_fingerprint']+'.npz')
    np.savez_compressed(path,X=np.zeros_like(data.X),y=data.y)
    with pytest.raises(ValueError, match='processed cache'):
        load_dataset('iris',cache_dir=tmp_path)
