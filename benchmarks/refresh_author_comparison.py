"""Refresh three-source evidence using saved labels without rerunning team fits."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd

from src.data import load_dataset
from src.metrics import evaluate_clustering
from src.performance import compare_author_results, source_hashes
from src.tracking import tracking_run
from src.utils import write_json


# isolate demonstrated effects from hypotheses using saved, unchanged predictions.
def audit_discrepancies(frame, authors):
    """Return validation and a labeled noise-policy counterfactual per dataset.

    Sentinel remapping is an evaluation sensitivity check, never a replacement
    for the original author output. It does not establish other causal effects.
    """
    rows = []
    for record in frame[frame.algorithm == 'gdpc'].to_dict('records'):
        path = authors / (record['dataset'] + '.json')
        if not path.exists():
            continue
        original = json.loads(path.read_text(encoding='utf-8'))
        if original.get('status') != 'success':
            continue
        dataset = load_dataset(record['dataset'], offline=True)
        if dataset.metadata['dataset_fingerprint'] != original['dataset_fingerprint']:
            raise ValueError('Author dataset fingerprint mismatch')
        labels = np.asarray(original['labels'], dtype=int)
        measured = evaluate_clustering(dataset.y, labels)
        for metric, value in measured.items():
            if abs(value - original[metric]) > 1e-12:
                raise ValueError('Saved author metric does not match its labels')
        sentinel = len(original['center_indices'])
        remapped = labels.copy()
        remapped[labels == sentinel] = -1
        sensitivity = evaluate_clustering(dataset.y, remapped)
        for metric in ['acc','ari','nmi','homogeneity']:
            rows.append({'dataset':record['dataset'],'metric':metric,
                         'original_author_metric':measured[metric],
                         'sentinel_to_noise_counterfactual':sensitivity[metric],
                         'difference_from_evaluation_policy':sensitivity[metric]-measured[metric],
                         'sentinel_count':int(np.count_nonzero(labels == sentinel)),
                         'evidence_level':'controlled metric-only counterfactual; original labels retained',
                         'not_a_cause_of_all_team_paper_differences':True})
    return pd.DataFrame(rows)


# create a separate review snapshot while preserving every previous run byte.
def main():
    """Copy measured artifacts once, update author tables, and log offline.

    Team prediction files and metrics are reused byte-for-byte; a separate review
    manifest records current reporting code without rewriting fit-time provenance.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--team-archive',type=Path,required=True)
    parser.add_argument('--authors',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--tracking',choices=['disabled','offline'],default='offline')
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Choose a new review output directory; old evidence is preserved.')
    shutil.copytree(args.team_archive,args.output)
    frame = pd.read_csv(args.output/'clustering_performance.csv')
    comparison = compare_author_results(frame,str(args.authors.resolve()))
    comparison.to_csv(args.output/'author_comparison.csv',index=False)
    audit = audit_discrepancies(frame,args.authors)
    audit.to_csv(args.output/'discrepancy_audit.csv',index=False)
    notes = ['# Review: evidence and remaining hypotheses', '',
             'No team algorithm was fitted again. The 36 valid predictions and their fit-time manifest are retained.', '',
             '## Demonstrated observations', '',
             '- Original function source is unchanged; only I/O and stage-boundary logging differ.',
             '- Segment 18/19 team predictions match exactly; the removed feature is constant after scaling.',
             '- Sentinel-to-noise changes the evaluation convention, not the clustering execution. Original author labels are retained.',
             '- The controlled metric-only counterfactual leaves ARI/NMI/Homogeneity invariant up to numerical rounding. Therefore sentinel label renaming alone does not explain their paper/team differences.', '',
             '## Effects measured on unchanged author predictions', '',
             '| Dataset | Sentinel samples | ACC original | ACC with sentinel as noise | Change |',
             '| --- | --- | --- | --- | --- |']
    for row in audit[audit.metric == 'acc'].to_dict('records'):
        notes.append(f'| {row["dataset"]} | {row["sentinel_count"]} | {row["original_author_metric"]:.6f} | {row["sentinel_to_noise_counterfactual"]:.6f} | {row["difference_from_evaluation_policy"]:.6f} |')
    notes.extend(['', '## Not causally established', '',
                  '- Different grouping ties, core traversal, boundary propagation and fallback indexing are observable code differences. Their separate contributions have not been isolated by changing the algorithms.',
                  '- The paper does not identify its exact data files, processed Machine labels, initialization and full software environment.',
                  '- Min-max defaults in perpy were verified; this does not establish every preprocessing decision used for Table 6.',
                  '- No verified 209 x 7 x 8 Machine target was found. Weka/OpenML metadata shows regression or a documented two-class transformation, not eight classes.',
                  '- Runtime values from the paper are scale references for timeout selection, not speed ratios measured on the same hardware.', '',
                  'The three-source CSV and review_manifest.json record current availability and provenance.'])
    (args.output/'review_analysis.md').write_text('\n'.join(notes)+'\n',encoding='utf-8')
    authors_snapshot = args.output/'author_results'
    authors_snapshot.mkdir()
    for name in frame.dataset.unique():
        source = args.authors/(name+'.json')
        if source.exists():
            shutil.copyfile(source,authors_snapshot/source.name)
    review = {'created_at':datetime.now(timezone.utc).isoformat(),
              'reused_team_archive':str(args.team_archive),'author_directory':str(args.authors),
              'team_fits_rerun':0,'current_reporting_source_sha256':source_hashes(),
              'measured_manifest_policy':'manifest.json copied unchanged from original measured run',
              'original_team_source_sha256':json.loads((args.team_archive/'manifest.json').read_text(encoding='utf-8'))['source_sha256'],
              'author_status_counts':comparison[['dataset','author_status']].drop_duplicates().author_status.value_counts().to_dict()}
    files = ['clustering_performance.csv','author_comparison.csv','discrepancy_audit.csv','table6_comparison.csv','review_analysis.md']
    with tracking_run('experiment-01-author-review',review,mode=args.tracking) as run:
        if run is not None:
            import wandb
            run.log({'three_source_comparison':wandb.Table(dataframe=comparison),
                     'noise_policy_sensitivity':wandb.Table(dataframe=audit)})
            artifact = wandb.Artifact('task06-author-review-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S'),type='experiment-evidence')
            for filename in files:
                artifact.add_file(str(args.output/filename),name=filename)
            for filename in authors_snapshot.glob('*.json'):
                artifact.add_file(str(filename),name='author_results/'+filename.name)
            run.log_artifact(artifact)
            review['wandb_offline_run_id'] = run.id
    write_json(args.output/'review_manifest.json',review)
    for path in (args.team_archive/'predictions').glob('*.json'):
        if path.read_bytes() != (args.output/'predictions'/path.name).read_bytes():
            raise AssertionError('A team prediction changed during reporting')
    print('Refreshed author comparison; zero team fits rerun:',args.output,flush=True)


if __name__ == '__main__':
    main()
