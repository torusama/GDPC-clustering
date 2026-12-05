"""Check that importing cloud evidence cannot silently replace local results."""

import hashlib
import json
from types import SimpleNamespace
import zipfile

import numpy as np
import pytest

from benchmarks import import_kaggle_author as importer
from src.metrics import evaluate_clustering


@pytest.fixture
def cloud(tmp_path, monkeypatch):
    download = tmp_path/'download'
    result = download/'results/authors/pendigits.json'
    result.parent.mkdir(parents=True)
    labels = [0, 0, 1, 1]
    source_hash = 'pinned-source'
    manifest = json.dumps({'sha256': {'tmp/task06-research/GDPC_release.py': source_hash}}).encode()
    archive = download/'source-and-data.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('bundle-manifest.json', manifest)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    record = dict(dataset='pendigits', status='success', source_sha256=source_hash,
                  dataset_fingerprint='same-data', labels=labels, **evaluate_clustering(labels, labels))
    result.write_text(json.dumps(record))
    context = {'job': 'pendigits', 'status': 'complete', 'author_status': 'success',
               'bundle_manifest_sha256': hashlib.sha256(manifest).hexdigest(),
               'verified_datasets': {'pendigits': {'fingerprint': 'same-data'}}}
    (download/'results/job.json').write_text(json.dumps(context))
    monkeypatch.setattr(importer, 'load_dataset', lambda *a, **kw:
                        SimpleNamespace(y=np.asarray(labels), metadata={'dataset_fingerprint': 'same-data'}))
    return download, tmp_path/'authors', digest, result


def test_valid_import_keeps_result_bytes_and_is_idempotent(cloud):
    download, authors, digest, result = cloud
    assert importer.import_result(download, authors, digest) == 'success'
    assert (authors/result.name).read_bytes() == result.read_bytes()
    assert importer.import_result(download, authors, digest) == 'success'
    assert (authors/'pendigits.kaggle.json').exists()


def test_import_refuses_existing_different_evidence(cloud):
    download, authors, digest, result = cloud
    authors.mkdir()
    target = authors/result.name
    target.write_bytes(b'old evidence')
    with pytest.raises(FileExistsError):
        importer.import_result(download, authors, digest)
    assert target.read_bytes() == b'old evidence'


def test_import_recomputes_metrics_and_rejects_wrong_bundle(cloud):
    download, authors, digest, result = cloud
    with pytest.raises(ValueError, match='submitted bundle'):
        importer.import_result(download, authors, '0'*64)
    record = json.loads(result.read_text())
    record['ari'] = .25
    result.write_text(json.dumps(record))
    with pytest.raises(ValueError, match='saved labels'):
        importer.import_result(download, authors, digest)
    assert not authors.exists()
