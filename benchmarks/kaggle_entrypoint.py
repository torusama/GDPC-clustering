"""Kaggle bootstrap template. Bundle builder prepends JOB and PAYLOAD_SHA256."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback
import zipfile


def extract_verified_payload(payload, destination, expected_sha256):
    """Verify the uploaded archive, rejecting paths outside the extraction root."""
    if hashlib.sha256(payload.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError('Uploaded source/data bundle SHA-256 mismatch.')
    destination = destination.resolve()
    with zipfile.ZipFile(payload) as archive:
        for entry in archive.infolist():
            if not (destination/entry.filename).resolve().is_relative_to(destination):
                raise ValueError('Archive entry escapes the project directory.')
        archive.extractall(destination)


def main():
    """Install an isolated environment in /tmp; retain only evidence as output."""
    working = Path('/kaggle/working')
    working.mkdir(exist_ok=True)
    status = working/'bootstrap_status.json'
    project = Path('/tmp/gdpc-project')
    interpreter = Path('/tmp/gdpc-env/bin/python')
    try:
        payloads = list(Path('/kaggle/input').rglob('gdpc-payload.bin'))
        if len(payloads) != 1:
            raise RuntimeError(f'Expected one gdpc-payload.bin, found {len(payloads)}')
        extract_verified_payload(payloads[0], project, PAYLOAD_SHA256)
        shutil.copyfile(payloads[0], working/'source-and-data.zip')
        status.write_text(json.dumps({'job': JOB, 'status': 'installing'}))
        # Kaggle's Debian Python can disable ensurepip. Seed the isolated venv
        # through the host pip rather than modifying the system interpreter.
        subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(interpreter.parents[1])], check=True)
        subprocess.run([sys.executable, '-m', 'pip', '--python', str(interpreter),
                        'install', 'pip', 'setuptools', 'wheel'], check=True)
        subprocess.run([str(interpreter), '-m', 'pip', 'install', '--disable-pip-version-check',
                        '-r', str(project/'kaggle-requirements.txt')], check=True)
        # perpy declares the deprecated "sklearn" distribution; the real
        # scikit-learn dependency is already pinned above. Do not edit perpy.
        subprocess.run([str(interpreter), '-m', 'pip', 'install', '--no-deps',
                        str(project/'tmp/task06-research/perpy-0.1.14.tar.gz')], check=True)
        environment = os.environ.copy()
        environment.update(PYTHONPATH=str(project), MPLBACKEND='Agg', WANDB_MODE='offline',
                           WANDB_DIR=str(working/'tracking'), PYTHONUNBUFFERED='1',
                           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                           NUMEXPR_NUM_THREADS='1')
        (working/'tracking').mkdir(exist_ok=True)
        status.write_text(json.dumps({'job': JOB, 'status': 'running', 'payload_sha256': PAYLOAD_SHA256}))
        subprocess.run([str(interpreter), '-X', 'utf8', '-m', 'benchmarks.kaggle_run',
                        '--job', JOB, '--output', str(working/'results')],
                       cwd=project, env=environment, check=True)
        status.write_text(json.dumps({'job': JOB, 'status': 'complete', 'payload_sha256': PAYLOAD_SHA256}))
    except Exception as error:
        status.write_text(json.dumps({'job': JOB, 'status': 'error', 'reason': str(error)}))
        (working/'bootstrap_error.txt').write_text(traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
