"""Recompute selected report metrics from saved predictions and verified inputs.

No estimators are fitted. Missing inputs, incomplete grids and inconsistent
scores stop report generation. Portable input snapshots allow offline checks.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from pathlib import PureWindowsPath

import numpy as np
import pandas as pd

from src.config import PROJECT_ROOT
from src.config import get_dataset_config
from src.contracts import DatasetBundle
from src.data import load_dataset
from src.metrics import evaluate_clustering
from src.supplemental_experiments import feature_distance_cutoff
from benchmarks.evidence_selection import selection

QUALITY = Path('results/experiment01_review/task06-kaggle-20261204-final')
RUNTIME = Path('results/experiment02_colab/20261206T075218409055')
ABLATION = Path('results/an_verification/20261210/experiment03')
IRIS = Path('results/an_verification/20261210/experiment04')
INPUTS = Path('results/an_verification/20261210/inputs')
METRICS = ('acc', 'ari', 'nmi', 'homogeneity')


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_verified_input(name, metadata, directory):
    """Read a portable input snapshot and recompute the loader's full fingerprint."""
    fingerprint = metadata['dataset_fingerprint']
    path = Path(directory) / f'{name}-{fingerprint}.npz'
    with np.load(path, allow_pickle=False) as stored:
        X, y = stored['X'], stored['y']
    provenance = {key: value for key, value in metadata.items() if key != 'dataset_fingerprint'}
    actual = hashlib.sha256(X.tobytes() + json.dumps(provenance, sort_keys=True).encode()
                            + json.dumps(y.tolist()).encode()).hexdigest()
    require(actual == fingerprint, f'{path}: input snapshot fingerprint mismatch')
    return DatasetBundle(name, X, y, metadata)


def validate_predictions(archive, frame, manifest, *, offline=True, input_directory=None):
    """Check every successful record against the original ordered X and y."""
    archive = Path(archive)
    datasets = {}
    checked = {}
    max_error = 0.0
    for row in frame.loc[frame.status == 'success'].itertuples():
        if row.dataset not in datasets:
            metadata = manifest['datasets'][row.dataset]
            if input_directory is not None:
                datasets[row.dataset] = load_verified_input(row.dataset, metadata, input_directory)
            else:
                options = dict(offline=offline, preprocessing='minmax')
                options.update(metadata.get('generator', {}))
                datasets[row.dataset] = load_dataset(row.dataset, **options)
        data = datasets[row.dataset]
        fingerprint = data.metadata['dataset_fingerprint']
        require(row.dataset_fingerprint == fingerprint,
                f'{row.dataset}: input fingerprint differs from measured data')
        require(manifest['datasets'][row.dataset]['dataset_fingerprint'] == fingerprint,
                f'{row.dataset}: manifest fingerprint differs from input')
        # The reviewed quality archive flattened its original runs/<id>/ layout.
        ref = Path(str(row.prediction_ref).replace('\\', '/'))
        require(not ref.is_absolute() and not PureWindowsPath(str(row.prediction_ref)).drive
                and '..' not in ref.parts, 'Unsafe prediction reference')
        path = archive / ref
        if not path.is_file() and archive.name == QUALITY.name:
            path = archive / 'predictions' / ref.name
        require(path.resolve().is_relative_to(archive.resolve()), 'Prediction resolves outside archive')
        prediction = json.loads(path.read_text(encoding='utf-8'))
        require(prediction['dataset_fingerprint'] == fingerprint,
                f'{path}: prediction fingerprint differs from input')
        labels = np.asarray(prediction['labels'])
        scores = evaluate_clustering(data.y, labels)
        for metric, score in scores.items():
            error = abs(float(getattr(row, metric)) - score)
            require(np.isfinite(error) and error <= 1e-12,
                    f'{path}: {metric} differs from saved-label score')
            max_error = max(max_error, error)
        require(row.n_noise == int(np.sum(labels == -1)), f'{path}: wrong noise count')
        require(row.n_clusters == len(set(labels) - {-1}), f'{path}: wrong cluster count')
        require(row.n_samples == len(data.X), f'{path}: wrong sample count')
        if hasattr(row, 'n_features'):
            require(row.n_features == data.X.shape[1], f'{path}: wrong feature count')
        if hasattr(row, 'seed'):
            require(row.seed == 42, f'{path}: wrong seed')
        identifier = manifest.get('experiment_id')
        if identifier == '01' and row.algorithm in ('gdpc', 'dpc'):
            require(np.isclose(row.dc, get_dataset_config(row.dataset)['paper_gdpc_dc'], atol=1e-14, rtol=0),
                    f'{path}: wrong declared distance cutoff')
        if identifier == '03':
            expected_dc = .718 if row.dataset == 'zoo' else .1
            require(np.isclose(row.dc, expected_dc, atol=1e-14, rtol=0), f'{path}: wrong ablation cutoff')
        if identifier == '04':
            expected_dc = feature_distance_cutoff(data.X, .02)
            require(np.isclose(row.dc, expected_dc, atol=1e-14, rtol=0), f'{path}: Iris cutoff is not feature-only 2% rule')
            require((row.algorithm == 'gdpc' and pd.isna(row.known_k))
                    or (row.algorithm != 'gdpc' and row.known_k == 3), f'{path}: wrong baseline information policy')
        require(np.isfinite(row.runtime_seconds) and row.runtime_seconds >= 0,
                f'{path}: missing or invalid measured runtime')
        if row.algorithm == 'gdpc' and hasattr(row, 'n_core_groups'):
            if identifier == '04':
                require(row.core_ratio == .7, f'{path}: wrong Iris core ratio')
            for key in ('n_core_groups', 'n_boundary_groups', 'density_threshold'):
                require(getattr(row, key) == prediction['metadata'][key], f'{path}: wrong {key}')
        checked[path.relative_to(archive).as_posix()] = file_digest(path)
    return dict(predictions_verified=len(checked), maximum_metric_error=max_error,
                prediction_sha256=checked,
                dataset_fingerprints={name: data.metadata['dataset_fingerprint']
                                      for name, data in datasets.items()})


def validate_grid(frame, expected, keys):
    """Reject incomplete, duplicate, unexpected or failed configurations."""
    actual = list(frame[list(keys)].itertuples(index=False, name=None))
    require(len(actual) == len(set(actual)), 'Duplicate experiment configurations')
    require(set(actual) == set(expected), 'Missing or unexpected experiment configurations')
    require(frame.status.isin(['success', 'blocked']).all(), 'Experiment contains failed or pending rows')


def validate_quality_table(frame, table, references):
    """Check generated Table 6 numbers against measurements and printed references."""
    lookup = {(r['dataset'], r['algorithm'], r['metric']): r for r in references}
    expected_keys = list(frame[['dataset', 'algorithm']].itertuples(index=False, name=None))
    validate_grid(table, expected_keys, ('dataset', 'algorithm'))
    measured = frame.set_index(['dataset', 'algorithm'])
    for row in table.itertuples():
        source = measured.loc[(row.dataset, row.algorithm)]
        require(row.status == source.status, 'Table 6 status differs from measured record')
        reference_dataset = source.get('reference_dataset', row.dataset)
        if not isinstance(reference_dataset, str):
            reference_dataset = row.dataset
        for metric in METRICS:
            reference = lookup.get((reference_dataset, row.algorithm, metric))
            paper_value = reference['value'] if reference else None
            score = source[metric] if source.status == 'success' else None
            comparable = source.status == 'success' and paper_value is not None and reference['status'] == 'confirmed'
            absolute = abs(score-paper_value) if comparable else None
            relative = absolute / abs(paper_value) * 100 if comparable and paper_value != 0 else None
            for suffix, expected in [('reproduced', score), ('reference', paper_value),
                                     ('absolute_error', absolute), ('relative_error_percent', relative)]:
                actual = getattr(row, f'{metric}_{suffix}')
                require(pd.isna(actual) if expected is None or pd.isna(expected)
                        else np.isclose(actual, expected, atol=1e-12, rtol=1e-12),
                        f'Table 6 {row.dataset}/{row.algorithm}/{metric}_{suffix} differs from evidence')


def verify_selected(*, root=PROJECT_ROOT, offline=True):
    """Return a fresh validation receipt for all four selected report archives."""
    root = Path(root)
    registry = selection(root)
    receipt = verify_paths(root=root, selected=registry['selected'], offline=offline,
                           input_directories=registry.get('input_directories', {}))
    from benchmarks.reproduction_scope import validate_scope
    quality = pd.read_csv(root / registry['selected']['01'] / 'clustering_performance.csv')
    receipt['scope_decision'] = validate_scope(root, quality)
    receipt['scientific_limits'] = receipt.pop('unresolved', [])
    return receipt


def verify_paths(*, root, selected, offline=True, experiment_ids=('01', '02', '03', '04'), input_directories=None):
    """Validate a candidate Colab batch before changing the report selection."""
    root = Path(root)
    receipts = {}
    input_directories = input_directories or {}
    for identifier, filename in (
        ('01', 'clustering_performance.csv'),
        ('03', 'ablation_study.csv'),
        ('04', 'new_dataset.csv'),
    ):
        if identifier not in experiment_ids:
            continue
        relative = Path(selected[identifier])
        archive = root / relative
        manifest_path = archive / 'manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        frame = pd.read_csv(archive / filename)
        config = manifest['config']
        if identifier == '01':
            require(config['datasets'] == ['zoo', 'thyroid', 'ecoli', 'machine', 'hayes_roth',
                                           'sobar_72', 'segment', 'pendigits']
                    and config['supplemental_datasets'] == ['segment19', 'letter']
                    and set(config['algorithms']) == {'gdpc', 'dpc', 'kmeans', 'fcm'},
                    'Quality archive does not match the declared report design')
            names = config['datasets'] + config['supplemental_datasets']
            expected = [(name, algorithm) for name in names for algorithm in config['algorithms']]
            keys = ('dataset', 'algorithm')
            blocked = frame.loc[frame.status == 'blocked']
            require(set(blocked.dataset) == {'machine'} and len(blocked) == 4,
                    'Only the four unverified Machine configurations may be blocked')
            require(blocked[list(METRICS)].isna().all().all(), 'Blocked rows contain fabricated scores')
        else:
            require(manifest.get('status') == 'complete', f'Experiment {identifier} is incomplete')
            require(frame.status.eq('success').all(), f'Experiment {identifier} is unfinished')
            measured = pd.read_csv(archive / 'measured_results.csv')
            pd.testing.assert_frame_equal(frame[measured.columns], measured)
            if identifier == '03':
                require(config['datasets'] == ['zoo', 'two_moons']
                        and config['core_ratios'] == [.3, .5, .7, .9, 1.]
                        and config['reference_ratio'] == .7,
                        'Ablation archive does not match the declared report design')
                keys = ('dataset', 'core_ratio')
                expected = [(name, ratio) for name in config['datasets'] for ratio in config['core_ratios']]
                reference = frame[frame.core_ratio == config['reference_ratio']].set_index('dataset')
                for metric in METRICS:
                    delta = frame[metric] - frame.dataset.map(reference[metric])
                    require(np.allclose(delta, frame[f'{metric}_delta_from_reference'], atol=1e-12, rtol=0),
                            f'Wrong {metric} delta from reference')
            else:
                require(config['datasets'] == ['iris']
                        and set(config['algorithms']) == {'gdpc', 'dpc', 'kmeans', 'fcm'},
                        'Iris archive does not match the declared report design')
                keys = ('dataset', 'algorithm')
                expected = [(name, algorithm) for name in config['datasets'] for algorithm in config['algorithms']]
        validate_grid(frame, expected, keys)
        if identifier == '01':
            references = json.loads((root / 'configs/paper_references.json').read_text(encoding='utf-8'))['references']
            validate_quality_table(frame, pd.read_csv(archive / 'table6_comparison.csv'), references)
        receipts[identifier] = {
            'archive': relative.as_posix(), 'rows': len(frame),
            'status_counts': frame.status.value_counts().to_dict(),
            'manifest_sha256': file_digest(manifest_path),
            'results_sha256': file_digest(archive / filename),
            **validate_predictions(archive, frame, manifest, offline=offline,
                                   input_directory=root / input_directories.get(identifier, selected['inputs'])),
        }

    if '02' not in experiment_ids:
        return dict(status='verified', checked_at_utc=datetime.now(timezone.utc).isoformat(),
                    model_fits=0, selected_experiments=receipts)
    runtime_relative = Path(selected['02'])
    runtime = root / runtime_relative
    raw = pd.read_csv(runtime / 'runtime_runs.csv')
    summary = pd.read_csv(runtime / 'runtime_comparison.csv')
    runtime_manifests = list((runtime / 'manifests').glob('*.json'))
    require(len(runtime_manifests) == 1, 'Expected exactly one runtime protocol manifest')
    runtime_manifest = json.loads(runtime_manifests[0].read_text(encoding='utf-8'))
    config = runtime_manifest['config']
    require(config['random_state'] == 42 and config['noise'] == .05 and config['dc'] == .1
            and config['shuffle'] is True and config['repeats'] == 5 and config['warmup'] == 1,
            'Runtime protocol differs from declared report design')
    require(raw.status.eq('success').all(), 'Runtime experiment contains unfinished fits')
    validate_grid(raw, [(n, a, r) for n in (2000, 4000, 6000, 8000, 10000)
                       for a in ('gdpc', 'dpc') for r in range(5)],
                  ('n_samples', 'algorithm', 'repeat'))
    validate_grid(summary.assign(status='success'), [(n, a) for n in (2000, 4000, 6000, 8000, 10000)
                                                     for a in ('gdpc', 'dpc')], ('n_samples', 'algorithm'))
    for row in summary.itertuples():
        subset = raw[(raw.n_samples == row.n_samples) & (raw.algorithm == row.algorithm)]
        times = subset.runtime_seconds
        require(np.isfinite(times).all() and times.ge(0).all(), 'Invalid runtime measurement')
        require(np.isclose(times.mean(), row.mean, atol=1e-12, rtol=0)
                and np.isclose(times.std(ddof=1), row.std, atol=1e-12, rtol=0),
                'Runtime summary differs from measured repeats')
        require(row.count == 5 and row.n_requested == 5 and bool(row.complete),
                'Runtime summary is marked incomplete or has wrong repeat counts')
    receipts['02'] = dict(archive=runtime_relative.as_posix(), measurements_verified=len(raw),
                          results_sha256=file_digest(runtime / 'runtime_runs.csv'),
                          summary_sha256=file_digest(runtime / 'runtime_comparison.csv'),
                          validation_scope='timing rows and summary; saved predictions are unavailable')
    return dict(status='verified', checked_at_utc=datetime.now(timezone.utc).isoformat(),
                model_fits=0, selected_experiments=receipts,
                unresolved=['machine_paper_labels', 'ecoli_and_pendigits_paper_shapes',
                            'author_code_pendigits_and_letter_timeouts'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    receipt = verify_selected()
    content = json.dumps(receipt, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding='utf-8')
    print(json.dumps({'status': receipt['status'], 'experiments': {
        key: {k: v for k, v in value.items() if k in ('predictions_verified', 'measurements_verified', 'status_counts')}
        for key, value in receipt['selected_experiments'].items()}}, indent=2))
