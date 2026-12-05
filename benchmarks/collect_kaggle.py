"""Fetch completed Kaggle jobs and safely import their measured author results."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

from benchmarks.import_kaggle_author import import_result
from src.utils import write_json


def collect(status_path):
    """Poll once, download complete jobs once, and persist retryable state."""
    state = json.loads(status_path.read_text(encoding='utf-8'))
    root = Path(__file__).resolve().parents[1]
    for name, job in state['jobs'].items():
        if job.get('downloaded') or job.get('state') == 'prepared_not_submitted':
            continue
        reference = job['kernel']+'/'+str(job['version']) if job.get('version') else job['kernel']
        result = subprocess.run(['kaggle', 'kernels', 'status', reference],
                                capture_output=True, text=True, encoding='utf-8', timeout=60)
        if result.returncode:
            job['poll_error'] = result.stderr[-2000:]
            continue
        job.pop('poll_error', None)
        terminal = 'COMPLETE' if 'COMPLETE' in result.stdout.upper() else 'ERROR' if 'ERROR' in result.stdout.upper() else None
        job['state'] = terminal.lower() if terminal else 'running_or_queued'
        if terminal is None:
            continue
        destination = status_path.parent/'downloads'/f'{name}-v{job.get("version", 1)}'
        destination.mkdir(parents=True, exist_ok=True)
        subprocess.run(['kaggle', 'kernels', 'output', reference, '-p', str(destination.resolve())], check=True)
        job['download_directory'] = str(destination.resolve())
        bootstrap = json.loads((destination/'bootstrap_status.json').read_text())
        job['bootstrap_status'] = bootstrap
        if bootstrap['status'] != 'complete':
            job['state'] = 'error'
        elif name in ('pendigits', 'letter'):
            job['author_status'] = import_result(destination,
                root/'results/author_reference/task06-extended-budget-20261204', state['payload_sha256'])
        job['downloaded'] = True
        write_json(status_path, state)
    state['checked_at'] = datetime.now(timezone.utc).isoformat()
    state['status'] = ('collected' if all(job.get('downloaded') for job in state['jobs'].values())
                       else 'remote_jobs_in_progress')
    write_json(status_path, state)
    if all(state['jobs'][name].get('author_status') in ('success', 'error', 'timeout', 'resource_blocked')
           for name in ('pendigits', 'letter')) and not state.get('final_review') and not state.get('final_review_error'):
        review = root/'results/experiment01_review/task06-kaggle-20261204-final'
        try:
            subprocess.run([sys.executable, '-X', 'utf8', '-m', 'benchmarks.finish_author_review',
                            '--authors', str(root/'results/author_reference/task06-extended-budget-20261204'),
                            '--team-archive', str(root/'results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899'),
                            '--output', str(review)], cwd=root, check=True)
            state['final_review'] = str(review.resolve())
        except (subprocess.CalledProcessError, OSError) as error:
            state['final_review_error'] = str(error)
            print(f'Final review needs attention: {error}', flush=True)
        write_json(status_path, state)
    return state


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--status', type=Path, default=Path('results/kaggle/launch_status.json'))
    parser.add_argument('--watch', action='store_true')
    args = parser.parse_args()
    while True:
        try:
            state = collect(args.status)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as error:
            if not args.watch:
                raise
            print(f'Collection interrupted; retrying in 60 seconds: {error}', flush=True)
            time.sleep(60)
            continue
        print(json.dumps({name: job['state'] for name, job in state['jobs'].items()}), flush=True)
        if not args.watch or state['status'] == 'collected':
            break
        time.sleep(60)
