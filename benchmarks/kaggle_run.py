"""Run one isolated CPU job and preserve Kaggle-specific evidence."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

import psutil
import numpy as np

from src.data import load_dataset
from src.tracking import tracking_run
from src.utils import environment_info, write_json


def verify_datasets(root):
    """Require identical preprocessed matrices and metadata to the local bundle."""
    expected = json.loads((root/'expected-datasets.json').read_text(encoding='utf-8'))
    verified = {}
    for name, record in expected.items():
        data = load_dataset(name, offline=True, **record['options'])
        fingerprint = data.metadata['dataset_fingerprint']
        detail = {'fingerprint': fingerprint, 'shape': list(data.X.shape)}
        if name == 'two_moons' and 'numeric_reference' in record:
            # Platform libm implementations can differ in the last bits of
            # sin/cos used by make_moons. Compare the actual matrices explicitly;
            # the ablation still uses one shared X for all five ratios.
            with np.load(root/record['numeric_reference'], allow_pickle=False) as reference:
                if data.X.shape != reference['X'].shape or not np.array_equal(data.y, reference['y']):
                    raise ValueError('Synthetic data shape/labels mismatch.')
                difference = float(np.max(np.abs(data.X-reference['X'])))
                if difference > 1e-14:
                    raise ValueError(f'Synthetic data differs beyond roundoff: {difference}')
            detail.update(reference_fingerprint=record['fingerprint'],
                          max_abs_feature_difference=difference, comparison_atol=1e-14,
                          comparison_policy='same generator settings and labels; feature roundoff checked explicitly')
        elif fingerprint != record['fingerprint']:
            raise ValueError(f'Dataset fingerprint mismatch: {name}')
        verified[name] = detail
    return verified


def command_log(command, root, log_path, timeout=None):
    """Persist stdout/stderr while also streaming logs into the Kaggle console."""
    print('Running:', ' '.join(map(str, command)), flush=True)
    with log_path.open('w', encoding='utf-8') as stream:
        if timeout is not None:
            result = subprocess.run(command, cwd=root, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
            print(log_path.read_text(encoding='utf-8'), flush=True)
            result.check_returncode()
        else:
            with subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding='utf-8', bufsize=1) as process:
                for line in process.stdout:
                    stream.write(line)
                    stream.flush()
                    print(line, end='', flush=True)
                if process.wait():
                    raise subprocess.CalledProcessError(process.returncode, command)


def main():
    """Verify data, run the requested job, and record all terminal failures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job', choices=['smoke', 'pendigits', 'letter', '03', '04'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    context = {'job': args.job, 'status': 'running', 'created_at': datetime.now(timezone.utc).isoformat(),
               'host': 'Kaggle CPU', 'environment': environment_info(),
               'machine': {'cpu_count': os.cpu_count(), 'ram_bytes': psutil.virtual_memory().total,
                           'processor': platform.processor()},
               'thread_settings': {key: os.environ.get(key) for key in
                                   ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']},
               'runtime_policy': 'Kaggle measurements kept separate from local Windows measurements',
               'bundle_manifest_sha256': hashlib.sha256((root/'bundle-manifest.json').read_bytes()).hexdigest()}
    write_json(output/'job.json', context)
    try:
        with (output/'packages.txt').open('w') as packages:
            subprocess.run([sys.executable, '-m', 'pip', 'freeze'], stdout=packages, check=True)
        context['verified_datasets'] = verify_datasets(root)
        if args.job == 'smoke':
            command_log([sys.executable, '-m', 'pytest', '-q', 'tests/test_author_supervision.py',
                         'tests/test_supplemental_experiments.py', 'tests/test_kaggle_bundle.py'],
                        root, output/'tests.txt', timeout=180)
            command_log([sys.executable, '-m', 'benchmarks.author_reference', '--dataset', 'zoo',
                         '--output', str(output/'zoo.json')], root, output/'author-smoke.txt', timeout=180)
            record = json.loads((output/'zoo.json').read_text())
            if record['status'] != 'success':
                raise RuntimeError(f'Original author functions failed smoke test: {record}')
        elif args.job in ('pendigits', 'letter'):
            authors = output/'authors'
            command_log([sys.executable, '-m', 'benchmarks.author_batch', '--datasets', args.job,
                         '--interpreter', sys.executable, '--output', str(authors),
                         '--previous', str(root/'absent-previous-results')], root, output/'supervisor.txt')
            record = json.loads((authors/(args.job+'.json')).read_text())
            context['author_status'] = record['status']
            with tracking_run('gdpc-author-'+args.job, context, mode='offline') as run:
                import wandb
                run.log({key: record[key] for key in ['acc', 'ari', 'nmi', 'homogeneity', 'runtime_seconds']
                         if key in record})
                artifact = wandb.Artifact('gdpc-kaggle-author-'+args.job, type='experiment-evidence')
                artifact.add_dir(str(authors))
                run.log_artifact(artifact)
                context['wandb_offline_run_id'] = run.id
        else:
            command_log([sys.executable, '-m', 'src.supplemental_experiments', args.job,
                         '--output', str(output/'experiment'), '--tracking', 'offline'],
                        root, output/'experiment.txt')
            # Execute the real Marimo notebook against the measured archive.
            environment = os.environ.copy()
            environment['GDPC_REUSE_ARCHIVE'] = str(output/'experiment')
            environment['WANDB_MODE'] = 'disabled'
            notebook = '03_ablation_study.py' if args.job == '03' else '04_new_dataset.py'
            subprocess.run([sys.executable, '-m', 'marimo', 'export', 'session',
                            str(root/'benchmarks/legacy_marimo'/notebook), '--force-overwrite', '--no-continue-on-error'],
                           cwd=root, env=environment, check=True)
            shutil.copyfile(root/'benchmarks/legacy_marimo/__marimo__/session'/(notebook+'.json'), output/(notebook+'.session.json'))
            subprocess.run([sys.executable, '-m', 'marimo', 'export', 'html',
                            str(root/'benchmarks/legacy_marimo'/notebook), '-o', str(output/'report.html')],
                           cwd=root, env=environment, check=True)
        context['status'] = 'complete'
    except Exception as error:
        context.update(status='error', reason=f'{type(error).__name__}: {error}')
        raise
    finally:
        context['finished_at'] = datetime.now(timezone.utc).isoformat()
        write_json(output/'job.json', context)
        print(json.dumps(context, indent=2), flush=True)


if __name__ == '__main__':
    main()
