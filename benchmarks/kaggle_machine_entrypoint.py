"""Run the Machine PRP hypothesis on Kaggle using a verified input bundle."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
import zipfile


# verify the uploaded bundle before unpacking it into the temporary directory.
def extract_bundle(bundle, destination, expected_hash):
    if hashlib.sha256(bundle.read_bytes()).hexdigest() != expected_hash:
        raise ValueError('Machine bundle SHA-256 does not match the submitted file.')
    destination = destination.resolve()
    with zipfile.ZipFile(bundle) as archive:
        for entry in archive.infolist():
            if not (destination / entry.filename).resolve().is_relative_to(destination):
                raise ValueError('Invalid path in Machine bundle.')
        archive.extractall(destination)


# prepare an isolated environment and run the two Machine feature schemas.
def main():
    working = Path('/kaggle/working')
    project = Path('/tmp/gdpc-machine')
    python = Path('/tmp/gdpc-machine-env/bin/python')
    status = working / 'status.json'
    try:
        bundles = list(Path('/kaggle/input').rglob('machine-bundle.bin'))
        if len(bundles) != 1:
            raise RuntimeError(f'Expected one Machine bundle, found {len(bundles)}.')
        extract_bundle(bundles[0], project, BUNDLE_SHA256)
        status.write_text(json.dumps({'status': 'installing', 'bundle_sha256': BUNDLE_SHA256}))
        subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(python.parents[1])], check=True)
        subprocess.run([sys.executable, '-m', 'pip', '--python', str(python),
                        'install', 'pip', 'setuptools', 'wheel'], check=True)
        subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(project / 'requirements-kaggle.txt')], check=True)
        subprocess.run([str(python), '-m', 'pip', 'install', '--no-deps',
                        str(project / 'perpy-0.1.14.tar.gz')], check=True)
        environment = os.environ.copy()
        environment.update(PYTHONPATH=str(project), MPLBACKEND='Agg', PYTHONUNBUFFERED='1',
                           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
        status.write_text(json.dumps({'status': 'running', 'bundle_sha256': BUNDLE_SHA256}))
        subprocess.run([str(python), '-X', 'utf8', '-m', 'benchmarks.machine_prp_review',
                        '--raw', str(project / 'machine.data'),
                        '--names', str(project / 'machine.names'),
                        '--source', str(project / 'GDPC_release.py'),
                        '--output', str(working / 'machine-results')],
                       cwd=project, env=environment, check=True)
        status.write_text(json.dumps({'status': 'complete', 'bundle_sha256': BUNDLE_SHA256,
                                      'scope': 'UCI PRP ranges hypothesis; paper labels unverified'}))
    except Exception as error:
        status.write_text(json.dumps({'status': 'error', 'reason': str(error)}))
        (working / 'error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise


if __name__ == '__main__':
    main()
