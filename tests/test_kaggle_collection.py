"""Check collection resumption and version-specific downloads without network."""

import json
from pathlib import Path
import subprocess

from benchmarks import collect_kaggle


def test_only_submitted_jobs_are_polled_and_downloaded(tmp_path, monkeypatch):
    path = tmp_path/'status.json'
    jobs = {'03': {'kernel': 'owner/ablation', 'version': 7, 'state': 'submitted'},
            'pendigits': {'state': 'prepared_not_submitted'},
            'letter': {'state': 'prepared_not_submitted'}}
    path.write_text(json.dumps({'jobs': jobs, 'payload_sha256': 'digest'}))
    commands = []

    def command(args, **kwargs):
        commands.append(args)
        if args[2] == 'output':
            destination = Path(args[-1])
            (destination/'bootstrap_status.json').write_text(json.dumps({'status': 'complete'}))
        return subprocess.CompletedProcess(args, 0, stdout='KernelWorkerStatus.COMPLETE', stderr='')

    monkeypatch.setattr(collect_kaggle.subprocess, 'run', command)
    state = collect_kaggle.collect(path)
    assert state['jobs']['03']['downloaded']
    assert all(command[3] == 'owner/ablation/7' for command in commands)
    collect_kaggle.collect(path)
    assert len(commands) == 2  # already collected evidence is reused


def test_final_review_is_created_only_after_both_author_results_imported(tmp_path, monkeypatch):
    path = tmp_path/'status.json'
    path.write_text(json.dumps({'jobs': {
        'pendigits': {'state': 'complete', 'downloaded': True, 'author_status': 'success'},
        'letter': {'state': 'complete', 'downloaded': True, 'author_status': 'timeout'},
    }}))
    commands = []
    monkeypatch.setattr(collect_kaggle.subprocess, 'run', lambda args, **kw: commands.append(args))
    state = collect_kaggle.collect(path)
    assert len(commands) == 1
    assert 'benchmarks.finish_author_review' in commands[0]
    assert state['final_review'].endswith('task06-kaggle-20261204-final')
    collect_kaggle.collect(path)
    assert len(commands) == 1
