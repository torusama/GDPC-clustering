"""Finish an author review automatically once all supervised datasets stop."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from src.utils import write_json


# accept only a complete terminal result, not a file still being written.
def completed_result(path):
    """Return whether JSON parsing succeeds and contains a terminal status."""
    try:
        record=json.loads(path.read_text(encoding='utf-8'))
    except (OSError,json.JSONDecodeError):
        return False
    return record.get('status') in ('success','error','timeout','resource_blocked')


# wait for independent results and publish a local review without fitting team models.
def main():
    """Run refresh, offline tracking, notebook session and HTML after completion.

    A status file remains available throughout. No Git or online publishing is
    performed. New report paths are required so existing artifacts remain intact.
    """
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--authors',type=Path,required=True)
    parser.add_argument('--team-archive',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--machine-review',type=Path,
                        help='Completed supplemental Machine hypothesis to attach to the HTML.')
    args=parser.parse_args()
    machine_review = args.machine_review
    if machine_review is None:
        candidate = Path('results/machine_reconstruction/prp-uci-ranges-20261204')
        machine_review = candidate if candidate.exists() else None
    if machine_review is not None:
        machine_manifest = json.loads((machine_review/'manifest.json').read_text(encoding='utf-8'))
        if machine_manifest.get('status') != 'complete' or machine_manifest.get('paper_label_rule_verified') is not False:
            raise ValueError('Machine appendix must be a completed, unconfirmed reconstruction hypothesis.')
    status=args.authors/'review_pipeline.json'
    if args.output.exists():
        raise FileExistsError('Review output already exists; refusing to overwrite.')
    required=['segment','segment19','pendigits','letter']
    while True:
        pending=[name for name in required if not completed_result(args.authors/(name+'.json'))]
        write_json(status,{'status':'waiting_for_author_runs' if pending else 'building_review',
                           'pending_datasets':pending,'output':str(args.output),'team_fits_rerun':0})
        if not pending:
            break
        time.sleep(30)
    commands=[
        [sys.executable,'-X','utf8','-m','benchmarks.refresh_author_comparison',
         '--authors',str(args.authors),'--team-archive',str(args.team_archive),'--output',str(args.output)],
        [sys.executable,'-X','utf8','-m','marimo','export','session',
         'notebooks/01_clustering_performance.py','--force-overwrite','--no-continue-on-error'],
        [sys.executable,'-X','utf8','-m','benchmarks.export_performance_report',str(args.output)],
    ]
    if machine_review is not None:
        commands[-1].extend(['--machine-review', str(machine_review.resolve())])
    environment=os.environ.copy()
    environment['GDPC_REUSE_ARCHIVE']=str(args.output.resolve())
    environment['WANDB_MODE']='offline'
    environment['PYTHONPATH']=str(Path.cwd())
    environment['WANDB_DIR']=str((args.authors/'tracking').resolve())
    Path(environment['WANDB_DIR']).mkdir(exist_ok=True)
    try:
        for index,command in enumerate(commands):
            write_json(status,{'status':'building_review','step':index+1,'command':command,
                               'output':str(args.output),'team_fits_rerun':0})
            result=subprocess.run(command,env=environment,capture_output=True,text=True,encoding='utf-8')
            (args.authors/f'review_step_{index+1}.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
            if result.returncode:
                raise RuntimeError(f'Review step {index+1} failed with code {result.returncode}; see step log')
        write_json(status,{'status':'complete','output':str(args.output),'team_fits_rerun':0,
                           'publication':'local HTML, Marimo session and W&B offline only'})
    except Exception as error:
        write_json(status,{'status':'error','reason':str(error),'output':str(args.output)})
        raise
    print('Local review pipeline complete:',args.output,flush=True)


if __name__=='__main__':
    main()
