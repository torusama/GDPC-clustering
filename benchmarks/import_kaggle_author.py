"""Import a completed author job after verifying its cloud/source provenance."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

import numpy as np

from src.data import load_dataset
from src.metrics import evaluate_clustering
from src.utils import write_json


def import_result(download, authors, expected_payload_sha256):
    """Preserve exact result bytes; reject changed inputs or existing results."""
    download, authors = Path(download), Path(authors)
    payload = download/'source-and-data.zip'
    if hashlib.sha256(payload.read_bytes()).hexdigest() != expected_payload_sha256:
        raise ValueError('Cloud source/data archive does not match the submitted bundle.')
    context = json.loads((download/'results/job.json').read_text(encoding='utf-8'))
    name = context['job']
    if name not in ('pendigits', 'letter') or context['status'] != 'complete':
        raise ValueError('Only complete Pendigits/Letter author jobs can be imported.')
    with zipfile.ZipFile(payload) as archive:
        manifest_bytes = archive.read('bundle-manifest.json')
        manifest = json.loads(manifest_bytes)
    if hashlib.sha256(manifest_bytes).hexdigest() != context['bundle_manifest_sha256']:
        raise ValueError('Cloud job references a different source manifest.')
    data = load_dataset(name, offline=True)
    fingerprint = data.metadata['dataset_fingerprint']
    if context['verified_datasets'][name]['fingerprint'] != fingerprint:
        raise ValueError('Cloud and local dataset fingerprints differ.')
    result = download/'results/authors'/(name+'.json')
    record = json.loads(result.read_text(encoding='utf-8'))
    if record.get('dataset') != name or record.get('status') != context['author_status']:
        raise ValueError('Author result does not match the completed cloud job.')
    if record['status'] not in ('success', 'timeout', 'error', 'resource_blocked'):
        raise ValueError('Author result is not terminal.')
    if record['status'] == 'success':
        if record['dataset_fingerprint'] != fingerprint:
            raise ValueError('Author result fingerprint mismatch.')
        if record['source_sha256'] != manifest['sha256']['tmp/task06-research/GDPC_release.py']:
            raise ValueError('Author source hash mismatch.')
        for metric, value in evaluate_clustering(data.y, np.asarray(record['labels'])).items():
            if abs(value-record[metric]) > 1e-12:
                raise ValueError('Author metric does not match saved labels.')
    authors.mkdir(parents=True, exist_ok=True)
    target = authors/result.name
    if target.exists() and target.read_bytes() != result.read_bytes():
        raise FileExistsError('Refusing to overwrite a different existing author result.')
    if not target.exists():
        shutil.copyfile(result, target)
    provenance = {'source_directory': str(download.resolve()), 'payload_sha256': expected_payload_sha256,
                  'result_sha256': hashlib.sha256(result.read_bytes()).hexdigest(),
                  'job': context, 'runtime_host': 'Kaggle CPU; separate from Windows measurements'}
    write_json(authors/(name+'.kaggle.json'), provenance)
    return record['status']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', type=Path, required=True)
    parser.add_argument('--authors', type=Path, required=True)
    parser.add_argument('--payload-sha256', required=True)
    args = parser.parse_args()
    print(import_result(args.download, args.authors, args.payload_sha256))
