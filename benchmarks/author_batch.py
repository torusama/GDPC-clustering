"""Supervise independent author GDPC runs with dataset-specific limits."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

import psutil

from src.utils import write_json

LIMITS = {'segment': 3600, 'segment19': 3600, 'pendigits': 14400, 'letter': 28800}


# run each missing dataset independently and preserve periodic resource observations.
def main():
    """Resume valid results, keep old evidence, and save failures per dataset.

    Timeouts allow about 3.4x the paper's Segment time and 4x its Pendigits time;
    Letter allows twice Pendigits because its identity/20k size differ. These
    are pragmatic caps, not predictions or comparable author hardware timings.
    RSS is sampled process memory, not a guaranteed peak measurement.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--previous', type=Path, default=Path('results/author_reference/task06-20261204'))
    parser.add_argument('--interpreter', default='tmp/task06-author-env/Scripts/python.exe')
    parser.add_argument('--datasets', nargs='+', default=list(LIMITS))
    parser.add_argument('--heartbeat-seconds', type=float, default=30)
    args = parser.parse_args()
    if args.heartbeat_seconds <= 0 or any(name not in LIMITS for name in args.datasets):
        parser.error('Use a positive heartbeat and supported full datasets.')
    args.output.mkdir(parents=True, exist_ok=True)
    plan_path = args.output / 'plan.json'
    plan = {'created_at':datetime.now(timezone.utc).isoformat(), 'limits_seconds':LIMITS,
            'paper_table7_seconds':{'segment':1046.281,'pendigits':3595.974},
            'timeout_reason':'dataset-specific conservative limits; 90 seconds was insufficient',
            'datasets':args.datasets,'previous_directory':str(args.previous),
            'initial_ram':dict(psutil.virtual_memory()._asdict()),
            'interpreter':args.interpreter,'heartbeat_seconds':args.heartbeat_seconds,
            'worker_sha256':hashlib.sha256(Path('benchmarks/author_reference.py').read_bytes()).hexdigest()}
    if not plan_path.exists():
        write_json(plan_path, plan)
    for path in args.previous.glob('*.json'):
        if path.stem in ['zoo','thyroid','ecoli','hayes_roth','sobar_72','machine']:
            target = args.output / path.name
            if not target.exists():
                shutil.copyfile(path, target)
    for name in args.datasets:
        result_path = args.output / (name + '.json')
        if result_path.exists():
            record = json.loads(result_path.read_text(encoding='utf-8'))
            print(name, 'preserved existing result:', record['status'], flush=True)
            continue
        progress = args.output / (name + '.progress.json')
        resource_log = args.output / (name + '.resources.jsonl')
        memory = psutil.virtual_memory()
        if memory.available < 128 * 1024**2:
            write_json(result_path, {'dataset':name,'status':'resource_blocked',
                       'reason':'Less than 128 MiB available RAM before worker launch',
                       'available_ram_bytes':memory.available})
            continue
        command = [args.interpreter,'-X','utf8','-m','benchmarks.author_reference',
                   '--dataset',name,'--output',str(result_path),'--progress',str(progress)]
        started = time.monotonic()
        maximum_rss = 0
        with (args.output / (name + '.stdout.txt')).open('w',encoding='utf-8') as log:
            process = subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
            observed = psutil.Process(process.pid)
            while process.poll() is None:
                elapsed = time.monotonic() - started
                try:
                    workers = [observed] + observed.children(recursive=True)
                    rss = sum(worker.memory_info().rss for worker in workers if worker.is_running())
                    cpu = sum(worker.cpu_times().user + worker.cpu_times().system for worker in workers if worker.is_running())
                except psutil.Error:
                    rss, cpu = 0, 0
                maximum_rss = max(maximum_rss,rss)
                snapshot = {'at':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':elapsed,
                            'rss_bytes':rss,'cpu_seconds':cpu,'available_ram_bytes':psutil.virtual_memory().available}
                if progress.exists():
                    snapshot['stage'] = json.loads(progress.read_text(encoding='utf-8'))['stage']
                with resource_log.open('a',encoding='utf-8') as stream:
                    stream.write(json.dumps(snapshot)+'\n')
                print(name, snapshot.get('stage','starting'), f'{elapsed:.1f}s', f'RSS={rss/1024**2:.1f} MiB',flush=True)
                if elapsed > LIMITS[name]:
                    for child in observed.children(recursive=True):
                        child.terminate()
                    process.terminate()
                    process.wait(timeout=30)
                    write_json(result_path, {'dataset':name,'status':'timeout','timeout_seconds':LIMITS[name],
                               'elapsed_wall_seconds':elapsed,'reason':'Configured full-dataset time budget exhausted',
                               'last_progress':json.loads(progress.read_text()) if progress.exists() else None})
                    break
                time.sleep(args.heartbeat_seconds)
        if not result_path.exists():
            write_json(result_path, {'dataset':name,'status':'error','reason':f'Worker exited with code {process.returncode}; see stdout log'})
        write_json(args.output / (name + '.supervision.json'), {'command':command,
            'elapsed_wall_seconds':time.monotonic()-started,'returncode':process.returncode,
            'maximum_sampled_rss_bytes':maximum_rss,'memory_scope':'sampled sum of worker process-tree RSS; not exact peak',
            'timeout_seconds':LIMITS[name],'result':str(result_path)})
        record = json.loads(result_path.read_text(encoding='utf-8'))
        print(name, 'finished:',record['status'],flush=True)


if __name__ == '__main__':
    main()
