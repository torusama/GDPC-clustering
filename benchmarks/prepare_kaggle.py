"""Build an allowlisted private Kaggle payload from the current working tree."""

import argparse
from datetime import datetime, timezone
import hashlib
import io
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import zipfile

import numpy as np

from src.data import load_dataset


def payload_files(root):
    """Select project code and exact cached inputs, excluding credentials/caches."""
    files = []
    for directory in ('src', 'benchmarks', 'tests'):
        files.extend((root/directory).glob('*.py'))
    files.extend((root/'configs').glob('*.json'))
    files.extend(root/name for name in ['pyproject.toml', 'requirements.txt',
        'benchmarks/legacy_marimo/03_ablation_study.py', 'benchmarks/legacy_marimo/04_new_dataset.py',
        'tmp/task06-research/GDPC_release.py', 'tmp/task06-research/perpy-0.1.14.tar.gz'])
    for dataset in ('zoo', 'pendigits', 'letter'):
        files.extend(path for path in (root/'data/raw'/dataset).iterdir()
                     if path.is_file() and not path.name.endswith('.tmp'))
    return sorted(set(files))


def build(root, destination, owner, slug):
    """Create a bundle and five private CPU kernel definitions; never upload."""
    root = Path(root).resolve()
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    dataset = destination/'dataset'
    dataset.mkdir()
    expected = {}
    synthetic_snapshot = None
    for name in ('zoo', 'pendigits', 'letter', 'iris', 'two_moons'):
        options = {'n_samples': 2000, 'noise': .05, 'random_state': 42, 'shuffle': True} if name == 'two_moons' else {}
        data = load_dataset(name, offline=True, **options)
        expected[name] = {'options': options, 'fingerprint': data.metadata['dataset_fingerprint']}
        if name == 'two_moons':
            stream = io.BytesIO()
            np.savez_compressed(stream, X=data.X, y=data.y)
            synthetic_snapshot = stream.getvalue()
            expected[name]['numeric_reference'] = 'expected-two-moons.npz'
    files = payload_files(root)
    manifest = {'created_at': datetime.now(timezone.utc).isoformat(),
                'git_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
                'source_policy': 'exact current working-tree files; includes uncommitted changes',
                'sha256': {str(path.relative_to(root)).replace('\\', '/'): hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in files},
                'author_source': 'https://github.com/yongbiaoLi/GDPC/blob/28b118fdb85e9f72782cf83669fba4602bfd5020/GDPC_release.py'}
    packages = ['numpy', 'scipy', 'scikit-learn', 'pandas', 'matplotlib', 'psutil',
                'threadpoolctl', 'marimo', 'wandb', 'pytest']
    requirements = '\n'.join(f'{name}=={version(name)}' for name in packages)+'\n'
    # Kaggle expands .zip inputs; .bin retains exact archive bytes for hashing.
    payload = dataset/'gdpc-payload.bin'
    with zipfile.ZipFile(payload, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, str(path.relative_to(root)).replace('\\', '/'))
        archive.writestr('expected-datasets.json', json.dumps(expected, indent=2))
        archive.writestr('expected-two-moons.npz', synthetic_snapshot)
        archive.writestr('bundle-manifest.json', json.dumps(manifest, indent=2))
        archive.writestr('kaggle-requirements.txt', requirements)
    digest = hashlib.sha256(payload.read_bytes()).hexdigest()
    (dataset/'dataset-metadata.json').write_text(json.dumps({
        'id': owner+'/'+slug, 'title': slug.replace('-', ' ').title(),
        'licenses': [{'name': 'other'}],
        'description': 'Private GDPC course experiment snapshot. Source and raw data remain copyright their original authors; no relicensing. Includes unchanged GDPC author functions for verification only, pinned perpy, UCI input provenance and team implementation. SHA256: '+digest,
    }, indent=2), encoding='utf-8')
    template = (root/'benchmarks/kaggle_entrypoint.py').read_text(encoding='utf-8')
    kernels = {}
    for job in ('smoke', 'pendigits', 'letter', '03', '04'):
        directory = destination/job
        directory.mkdir()
        title = f'{slug}-{job}'
        kernel_id = owner+'/'+title
        (directory/'run.py').write_text(f'JOB = {job!r}\nPAYLOAD_SHA256 = {digest!r}\n'+template, encoding='utf-8')
        (directory/'kernel-metadata.json').write_text(json.dumps({
            'id': kernel_id, 'title': title, 'code_file': 'run.py', 'language': 'python',
            'kernel_type': 'script', 'is_private': True, 'enable_gpu': False,
            'enable_internet': True, 'dataset_sources': [owner+'/'+slug],
            'competition_sources': [], 'kernel_sources': [],
        }, indent=2), encoding='utf-8')
        kernels[job] = kernel_id
    receipt = {'payload_sha256': digest, 'payload_bytes': payload.stat().st_size,
               'dataset': owner+'/'+slug, 'kernels': kernels, 'uploaded': False,
               'included_files': len(files)}
    (destination/'receipt.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps(receipt, indent=2))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--owner', required=True)
    parser.add_argument('--slug', default='gdpc-cpu-20261204')
    args = parser.parse_args()
    build(Path(__file__).resolve().parents[1], args.destination, args.owner, args.slug)
