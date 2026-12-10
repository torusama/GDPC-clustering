"""Verify the prospective GitHub file set and optionally test an isolated copy."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[1]


def git_paths(*arguments):
    output = subprocess.check_output(['git', *arguments, '-z'], cwd=ROOT)
    return {item.decode('utf-8') for item in output.split(b'\0') if item}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-checks', action='store_true')
    args = parser.parse_args()
    tracked = git_paths('ls-files', '--cached')
    untracked = git_paths('ls-files', '--others', '--exclude-standard')
    candidates = sorted(filename for filename in tracked | untracked if (ROOT / filename).is_file())
    files = set(candidates)
    required = {'README.md', 'Report.pdf', 'paper/paper.pdf', 'requirements.txt',
                'requirements-colab.txt', 'pyproject.toml', '.env.example',
                'configs/report_evidence.json', 'configs/reproduction_scope.json', 'report/main.tex',
                'notebooks/01_clustering_performance.ipynb', 'notebooks/02_runtime_comparison.ipynb',
                'notebooks/03_ablation_study.ipynb', 'notebooks/04_new_dataset.ipynb'}
    missing = sorted(required - files)
    prohibited = []
    key = dotenv_values(ROOT / '.env').get('WANDB_API_KEY', '')
    key_hits = []
    oversized = []
    total = 0
    for filename in candidates:
        path = Path(filename)
        if ((path.name.startswith('.env') and filename != '.env.example')
                or any(part in {'tmp', 'node_modules', '__pycache__', '.pytest_cache', '.venv', '__marimo__'}
                       for part in path.parts)):
            prohibited.append(filename)
        content = (ROOT / filename).read_bytes()
        total += len(content)
        if key and key.encode() in content:
            key_hits.append(filename)
        if len(content) > 100 * 1024 * 1024:
            oversized.append(filename)
    broken_links = []
    # The required submission entry points must work in the published set.
    for filename in ('README.md', 'notebooks/README.md', 'report/README.md',
                     'docs/GITHUB_PACKAGING.md', 'docs/getting-started.md'):
        source = (ROOT / filename).read_text(encoding='utf-8')
        for match in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', source):
            target = match.group(1).strip('<>').split('#')[0]
            if not target or '://' in target or target.startswith('mailto:'):
                continue
            resolved = ((ROOT / filename).parent / unquote(target)).resolve()
            if ROOT.resolve() not in resolved.parents and resolved != ROOT.resolve():
                broken_links.append({'page': filename, 'target': target})
            else:
                relative = resolved.relative_to(ROOT.resolve()).as_posix()
                if relative not in files and not any(item.startswith(relative.rstrip('/') + '/') for item in files):
                    broken_links.append({'page': filename, 'target': target})
    registry = json.loads((ROOT / 'configs/report_evidence.json').read_text())
    for identifier, directory in registry['selected'].items():
        if not any(filename.startswith(directory.rstrip('/') + '/') for filename in files):
            missing.append('selected evidence ' + identifier + ': ' + directory)
    result = dict(status='passed' if not any([missing, prohibited, key_hits, oversized, broken_links]) else 'failed',
                  scope='Prospective file-set validation, not final submission approval',
                  file_count=len(files), total_bytes=total, missing=missing,
                  prohibited=prohibited, credential_matches=key_hits,
                  over_github_100_mib_limit=oversized, broken_entry_links=broken_links,
                  remote_publication='not performed', internal_task_spreadsheet_required=False,
                  remaining_handoff_checks=['Anonymous W&B visibility: project is private',
                                            'Fresh Colab execution of the revised optional measurement setup is not certified',
                                            'Commit and publish the reviewed local version'])
    if result['status'] != 'passed':
        print(json.dumps(result, indent=2))
        raise SystemExit(1)
    if args.run_checks:
        snapshot = ROOT / 'tmp' / ('github-preflight-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        snapshot.mkdir(parents=True)
        for filename in candidates:
            destination = snapshot / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / filename, destination)
        checks = []
        for command in ([sys.executable, '-X', 'utf8', '-m', 'pytest', '-q'],
                        [sys.executable, '-X', 'utf8', '-m', 'benchmarks.verify_evidence'],
                        [sys.executable, '-X', 'utf8', 'report/build_tables.py'],
                        [sys.executable, '-X', 'utf8', 'tools/verify_notebook_execution.py']):
            process = subprocess.run(command, cwd=snapshot, capture_output=True, text=True, encoding='utf-8')
            checks.append({'command': command[3:], 'exit_code': process.returncode,
                           'stdout_tail': process.stdout[-1800:], 'stderr_tail': process.stderr[-1000:]})
            print(json.dumps(checks[-1], indent=2), flush=True)
            if process.returncode:
                result['status'] = 'failed'
                break
        result.update(isolated_copy=True, checks=checks,
                      private_env_present=(snapshot / '.env').exists(),
                      raw_cache_present=(snapshot / 'data/raw/zoo/source').exists())
    receipt = ROOT / 'results/colab/github_package_validation.json'
    receipt.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key != 'checks'}, indent=2))
    if result['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
