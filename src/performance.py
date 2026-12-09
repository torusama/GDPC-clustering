"""Tables, figures and reproducibility evidence for Experiment 01."""

import hashlib
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from .config import PROJECT_ROOT, get_dataset_config
from .utils import write_json


# identify the source and configuration bytes used by this experiment.
def source_hashes():
    """Return SHA-256 by relative path for the algorithm and protocol files."""
    paths = ['src/gdpc.py', 'src/dpc.py', 'src/kmeans.py', 'src/fcm.py',
             'src/data.py', 'src/metrics.py', 'src/experiments.py',
             'src/experiment_workflows.py', 'src/performance.py',
             'configs/datasets.json', 'configs/experiments.json',
             'configs/paper_references.json', 'notebooks/01_clustering_performance.py']
    hashes = {}
    for name in paths:
        hashes[name] = hashlib.sha256((PROJECT_ROOT / name).read_bytes()).hexdigest()
    return hashes


# compare the paper dataset dimensions with the data actually loaded.
def dataset_audit(manifest):
    """Return one row per requested dataset, including missing-data reasons.

    Shapes from the registry describe the paper, not proof of author-matched
    preprocessing. Blocked datasets remain explicit rather than disappearing.
    """
    rows = []
    names = manifest['config']['datasets'] + manifest['config'].get('supplemental_datasets', [])
    for name in names:
        try:
            config = get_dataset_config(name)
        except KeyError:
            config = {}
        observed = manifest['datasets'].get(name, {})
        paper_shape = config.get('paper_shape', {})
        actual_shape = observed.get('observed_shape', config.get('observed_shape') or {})
        row = {'dataset': name, 'status': 'loaded' if observed else 'blocked',
               'paper_match_status': observed.get('paper_match_status', 'unresolved'),
               'source_url': observed.get('source_url', config.get('source_url')),
               'source_sha256': observed.get('sha256'),
               'source_files': str(observed.get('sources', [])),
               'partitions': str(observed.get('partitions', [])),
               'dropped_columns': str(observed.get('dropped_columns', [])),
               'experiment_scope': 'main' if name in manifest['config']['datasets'] else 'supplemental',
               'dataset_fingerprint': observed.get('dataset_fingerprint'),
               'reason': manifest.get('dataset_errors', {}).get(name, ''),
               'shape_evidence': 'loaded_this_run' if observed else 'registry_only'}
        for key in ['n_samples', 'n_features', 'n_classes']:
            row['paper_' + key] = paper_shape.get(key)
            row['observed_' + key] = actual_shape.get(key)
        rows.append(row)
    return pd.DataFrame(rows)


# draw the measured metrics without assigning numerical scores to blocked cases.
def plot_quality(frame, output):
    """Save a four-panel metric chart from successful measured rows; return path."""
    successful = frame[frame['status'] == 'success']
    figure, axes = plt.subplots(2, 2, figsize=(12, 8))
    for metric, axis in zip(['ari', 'nmi', 'homogeneity', 'acc'], axes.flat):
        if len(successful):
            values = successful.pivot(index='dataset', columns='algorithm', values=metric)
            colors = {'gdpc': '#2ca02c', 'dpc': '#1f77b4', 'kmeans': '#d62728', 'fcm': '#ff7f0e'}
            values.plot.bar(ax=axis, rot=30, color=[colors[name] for name in values.columns])
            axis.set_ylim(min(-0.1, float(values.min().min()) - 0.05), 1.05)
        else:
            axis.text(0.5, 0.5, 'No measured results', ha='center', transform=axis.transAxes)
        axis.set(title=metric.upper(), xlabel='Dataset', ylabel='Measured score')
    figure.suptitle('Experiment 01: measured quality (available datasets only)')
    figure.tight_layout()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=160, bbox_inches='tight')
    plt.close(figure)
    return output


# show paper and reproduced scores side by side for the three reported metrics.
def plot_paper_comparison(comparison, output):
    """Save matched score pairs; missing or ambiguous references are excluded."""
    figure, axes = plt.subplots(1, 3, figsize=(13, 4))
    for metric, axis in zip(['ari', 'nmi', 'homogeneity'], axes):
        selected = comparison[(comparison.metric == metric) &
                              (comparison.comparison_status == 'confirmed')]
        for algorithm, rows in selected.groupby('algorithm'):
            colors = {'gdpc': '#2ca02c', 'dpc': '#1f77b4', 'kmeans': '#d62728', 'fcm': '#ff7f0e'}
            axis.scatter(rows.reference, rows.reproduced, label=algorithm, s=35, color=colors[algorithm])
        axis.plot([-0.1, 1], [-0.1, 1], color='gray', linestyle='--', linewidth=1)
        axis.set(title=metric.upper(), xlabel='Paper score', ylabel='Reproduced score',
                 xlim=(-0.1, 1.02), ylim=(-0.1, 1.02))
        if len(selected):
            axis.legend(fontsize=8)
    figure.suptitle('Table 6 comparison: dashed line indicates equal scores')
    figure.tight_layout()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=160, bbox_inches='tight')
    plt.close(figure)
    return output


# write a readable summary derived from the actual measured records.
def write_analysis(frame, comparison, audit, output):
    """Write an English Markdown analysis with coverage and observed deltas.

    Relative errors use absolute reference magnitude and remain undefined for
    zero references. ACC has no author-reported reference in Table 6.
    """
    successes = int((frame.status == 'success').sum())
    blocked = int((frame.status == 'blocked').sum())
    errors = int((frame.status == 'error').sum())
    lines = ['# Experiment 01: Results and Analysis', '',
             f'Run: `{frame.run_id.iloc[0]}`. {successes} successful, {blocked} blocked, {errors} errors.', '',
             'Blocked cases retain blank metric cells. The eight-dataset paper scope is not fully reproduced.', '',
             '## Dataset Coverage', '',
             '| Dataset | Status | Limitation |', '| --- | --- | --- |']
    for row in audit.to_dict('records'):
        lines.append(f"| {row['dataset']} | {row['status']} | {row['reason']} |")
    lines.extend(['', '## Observed Differences', '',
                  '| Dataset | Algorithm | Metric | Paper | Reproduced | Absolute error | Relative error (%) |',
                  '| --- | --- | --- | --- | --- | --- | --- |'])
    selected = comparison[comparison.comparison_status == 'confirmed']
    selected = selected.sort_values('absolute_error', ascending=False).head(12)
    for row in selected.to_dict('records'):
        relative = row['relative_error_percent']
        relative_text = 'undefined (paper = 0)'
        if pd.notna(relative):
            relative_text = f'{relative:.3f}'
        lines.append(f"| {row['dataset']} | {row['algorithm']} | {row['metric']} | "
                     f"{row['reference']:.5f} | {row['reproduced']:.5f} | "
                     f"{row['absolute_error']:.5f} | {relative_text} |")
    lines.extend(['', '## Interpretation', '',
                  '- `perpy` 0.1.14/0.2.7 applies Min–Max scaling by default; the full author dataset files and Table 6 preprocessing have not been confirmed.',
                  '- DPC receives the known class count, uses the team GDPC cutoff, and selects the root followed by gamma-ranked centres. The paper does not specify this same centre rule.',
                  '- GDPC is not forced to return the class count. Read `n_clusters` and `n_noise` with the metrics; sample order and tie rules can affect the result.',
                  '- K-Means and FCM use seed 42 and the recorded parameters. The authors’ initialization, restart count, and convergence settings are not confirmed.',
                  '- ACC uses Hungarian matching and counts noise assignments as incorrect. ARI/NMI/homogeneity include every sample and treat `-1` as a predicted cluster.',
                  '- These are plausible explanations, not experiments isolating each cause. The team did not tune `dc` or the seed using ground-truth labels.',
                  '- ACC is supplementary and has no author value for a difference calculation. A zero reference has absolute error only.',
                  '- The paper PDF prints Ecoli/FCM NMI as `054486`; the raw text is retained without guessing a decimal point.',
                  '- The shared W&B project contains selected archive-only runs for Experiments 01–04. Their publication did not refit models.', '',
                  'Each fit saves labels, centres, and metadata; the manifest records configuration, data source, fingerprint, environment, and source hashes.',
                  'The timer covers `fit_predict` only. These timings do not reproduce the paper’s Table 7 or Figure 9 timing experiment.', ''])
    Path(output).write_text('\n'.join(lines), encoding='utf-8')


# export all Experiment 01 tables and figures into the archived run directory.
def export_performance(frame, comparison, manifest, output):
    """Save measured rows, Table 6 layout, audit, figures and analysis.

    Returns relative artifact filenames for optional W&B upload. Input tables
    are not mutated; incomplete combinations keep missing values and statuses.
    """
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output / 'clustering_performance.csv', index=False)
    audit = dataset_audit(manifest)
    audit.to_csv(output / 'dataset_audit.csv', index=False)
    table = frame[['dataset', 'algorithm', 'status', 'paper_match_status', 'experiment_scope']].copy() if 'paper_match_status' in frame else frame[['dataset', 'algorithm', 'status']].copy()
    for metric in ['ari', 'nmi', 'homogeneity', 'acc']:
        values = comparison[comparison.metric == metric]
        for name in ['reproduced', 'reference', 'absolute_error', 'relative_error_percent']:
            table = table.merge(values[['dataset', 'algorithm', name]].rename(
                columns={name: metric + '_' + name}), on=['dataset', 'algorithm'], how='left')
    table.to_csv(output / 'table6_comparison.csv', index=False)
    if 'experiment_scope' in frame:
        frame[frame.experiment_scope == 'main'].to_csv(output / 'main_results.csv', index=False)
        frame[frame.experiment_scope == 'supplemental'].to_csv(output / 'supplemental_results.csv', index=False)
    plot_quality(frame, output / 'figures' / 'quality_comparison.png')
    plot_paper_comparison(comparison, output / 'figures' / 'paper_comparison.png')
    write_analysis(frame, comparison, audit, output / 'analysis.md')
    summary = {'run_id': manifest['run_id'], 'expected_combinations': len(frame),
               'successful': int((frame.status == 'success').sum()),
               'blocked': int((frame.status == 'blocked').sum()),
               'errors': int((frame.status == 'error').sum()),
               'full_reproduction': False,
               'comparison_scope': 'reference_only; author preprocessing and dataset identities not all confirmed',
               'publication_status': 'local_only'}
    write_json(output / 'summary.json', summary)
    return ['clustering_performance.csv', 'clustering_comparison.csv', 'table6_comparison.csv',
            'dataset_audit.csv', 'analysis.md', 'summary.json',
            'figures/quality_comparison.png', 'figures/paper_comparison.png']


# compare unchanged author-function runs with paper and team on identical inputs.
def compare_author_results(frame, directory=None):
    """Return three-source scores with explicit unavailable or mismatched rows.

    Author JSON files are produced in an isolated interpreter by
    benchmarks.author_reference. Never reuse scores with a different dataset
    fingerprint. Paper ACC and failed author-run scores remain missing.
    """
    import json
    from .config import load_config
    references = load_config('paper_references.json')['references']
    lookup = {(row['dataset'], row['metric']): row['value'] for row in references
              if row['algorithm'] == 'gdpc' and row['status'] == 'confirmed'}
    rows = []
    for record in frame[frame.algorithm == 'gdpc'].to_dict('records'):
        original = {}
        if directory:
            path = PROJECT_ROOT / directory / (record['dataset'] + '.json')
            if path.exists():
                original = json.loads(path.read_text(encoding='utf-8'))
        status = original.get('status', 'not_run')
        if status == 'success' and original.get('dataset_fingerprint') != record.get('dataset_fingerprint'):
            status = 'fingerprint_mismatch'
        reference_dataset = record.get('reference_dataset')
        if not isinstance(reference_dataset, str):
            reference_dataset = record['dataset']
        for metric in ['ari', 'nmi', 'homogeneity', 'acc']:
            author_score = original.get(metric) if status == 'success' else None
            team_score = record.get(metric) if record['status'] == 'success' else None
            paper_score = lookup.get((reference_dataset, metric))
            difference = None
            relative = None
            if author_score is not None and team_score is not None:
                difference = abs(team_score - author_score)
                if author_score != 0:
                    relative = difference / abs(author_score) * 100
            author_paper_error = None
            author_paper_relative = None
            if author_score is not None and paper_score is not None:
                author_paper_error = abs(author_score - paper_score)
                if paper_score != 0:
                    author_paper_relative = author_paper_error / abs(paper_score) * 100
            rows.append({'dataset': record['dataset'], 'metric': metric,
                         'paper_reported': paper_score, 'author_code': author_score,
                         'team_implementation': team_score, 'author_status': status,
                         'author_reason': original.get('reason', ''),
                         'team_author_absolute_error': difference,
                         'team_author_relative_error_percent': relative,
                         'author_paper_absolute_error': author_paper_error,
                         'author_paper_relative_error_percent': author_paper_relative,
                         'author_source_sha256': original.get('source_sha256'),
                         'author_runtime_seconds': original.get('runtime_seconds'),
                         'paper_match_status': record.get('paper_match_status', 'blocked'),
                         'author_execution': 'unchanged_functions_with_io_adapter',
                         'reference_dataset': reference_dataset})
    return pd.DataFrame(rows)
