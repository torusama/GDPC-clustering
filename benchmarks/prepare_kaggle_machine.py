"""Prepare the measured Machine hypothesis as a private Kaggle CPU job."""

import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import zipfile


# package the same measured source and input bytes without credentials.
def main():
    root = Path(__file__).resolve().parents[1]
    archive = root / 'results/machine_reconstruction/prp-uci-ranges-20261204'
    output = root / 'tmp/kaggle-machine-prp-20261205-v2'
    output.mkdir(parents=True, exist_ok=False)
    dataset = output / 'dataset'
    kernel = output / 'kernel'
    dataset.mkdir()
    kernel.mkdir()
    manifest = json.loads((archive / 'manifest.json').read_text(encoding='utf-8'))
    files = {}
    for name, expected_hash in manifest['source_sha256'].items():
        source = archive / 'measured_source' / name
        if hashlib.sha256(source.read_bytes()).hexdigest() != expected_hash:
            raise ValueError(f'Measured source mismatch: {name}')
        files[name] = source
    for directory, pattern in (('src', '*.py'), ('configs', '*.json')):
        for source in (root / directory).glob(pattern):
            name = source.relative_to(root).as_posix()
            if name not in files:
                files[name] = source
    for name in ('machine.data', 'machine.names', 'GDPC_release.py'):
        source = archive / name
        if hashlib.sha256(source.read_bytes()).hexdigest() != manifest['sources'][name]['sha256']:
            raise ValueError(f'Input source mismatch: {name}')
        files[name] = source
    files['perpy-0.1.14.tar.gz'] = root / 'tmp/task06-research/perpy-0.1.14.tar.gz'
    packages = ('numpy', 'scipy', 'scikit-learn', 'pandas', 'matplotlib', 'psutil', 'threadpoolctl')
    requirements = '\n'.join(f'{name}=={version(name)}' for name in packages) + '\n'
    bundle = dataset / 'machine-bundle.bin'
    with zipfile.ZipFile(bundle, 'w', compression=zipfile.ZIP_DEFLATED) as packed:
        for name, source in files.items():
            packed.write(source, name)
        packed.writestr('requirements-kaggle.txt', requirements)
    digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
    dataset_id = 'vtan2405/gdpc-machine-prp-20261205'
    kernel_id = 'vtan2405/gdpc-machine-prp-20261205-run'
    (dataset / 'dataset-metadata.json').write_text(json.dumps({
        'id': dataset_id, 'title': 'GDPC Machine PRP 20261205',
        'licenses': [{'name': 'other'}],
        'description': 'Private research bundle. UCI data and author code retain their original licenses. Eight PRP ranges are an unverified reconstruction hypothesis.'
    }, indent=2), encoding='utf-8')
    template = (root / 'benchmarks/kaggle_machine_entrypoint.py').read_text(encoding='utf-8')
    (kernel / 'run.py').write_text(f'BUNDLE_SHA256 = {digest!r}\n' + template, encoding='utf-8')
    (kernel / 'kernel-metadata.json').write_text(json.dumps({
        'id': kernel_id, 'title': 'gdpc-machine-prp-20261205-run', 'code_file': 'run.py',
        'language': 'python', 'kernel_type': 'script', 'is_private': True,
        'enable_gpu': False, 'enable_internet': True, 'dataset_sources': [dataset_id],
        'competition_sources': [], 'kernel_sources': [], 'model_sources': []
    }, indent=2), encoding='utf-8')
    receipt = {'dataset': dataset_id, 'kernel': kernel_id, 'bundle_sha256': digest,
               'scope': 'UCI PRP ranges hypothesis; paper labels unverified'}
    (output / 'receipt.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
