"""Test UCI's published PRP ranges as a labeled Machine reconstruction hypothesis.

This does not certify the unpublished preprocessing used in the GDPC paper.
The existing Machine row in the primary reproduction remains blocked.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

from src.data import preprocess
from src.experiment_workflows import create_model
from src.metrics import evaluate_clustering
from src.utils import environment_info, write_json

RAW_SHA256 = 'c95f0e52fb8381a14a24aa7e9f4b50f72a08639ecfd8cc619ab779919dbd448b'
PRP_UPPER_BOUNDS = np.array([20, 100, 200, 300, 400, 500, 600])
PRP_COUNTS = [31, 121, 27, 13, 7, 4, 2, 4]
HARDWARE = ['MYCT', 'MMIN', 'MMAX', 'CACH', 'CHMIN', 'CHMAX']
SOURCE = 'https://archive.ics.uci.edu/ml/machine-learning-databases/cpu-performance/'


def prp_range_labels(prp):
    """Use the eight ranges in machine.names, not quantiles or fitted cutoffs."""
    prp = np.asarray(prp, dtype=float)
    if prp.ndim != 1 or not len(prp) or not np.isfinite(prp).all() or np.any(prp < 0):
        raise ValueError('PRP must be a nonempty finite nonnegative vector.')
    return np.digitize(prp, PRP_UPPER_BOUNDS, right=True).astype(int)


def read_hypothesis(raw):
    """Verify raw bytes and construct source-defined labels without using scores."""
    if hashlib.sha256(raw).hexdigest() != RAW_SHA256:
        raise ValueError('Machine raw SHA-256 does not match the audited UCI file.')
    rows = [line.split(',') for line in raw.decode('ascii').splitlines() if line]
    if len(rows) != 209 or any(len(row) != 10 for row in rows):
        raise ValueError('Expected all 209 UCI rows and ten raw fields.')
    values = np.asarray([row[2:] for row in rows], dtype=float)
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite UCI fields.')
    labels = prp_range_labels(values[:, 6])
    if np.bincount(labels, minlength=8).tolist() != PRP_COUNTS:
        raise ValueError('PRP range counts differ from the published UCI distribution.')
    return values, labels


def intrinsic_metrics(X, labels):
    """Evaluate non-noise points, returning null for undefined partitions."""
    keep = labels >= 0
    subset, groups = X[keep], labels[keep]
    count = len(np.unique(groups))
    result = {'intrinsic_evaluated_samples': int(keep.sum()),
              'intrinsic_coverage': float(keep.mean()),
              'silhouette': None, 'davies_bouldin': None, 'calinski_harabasz': None}
    if not 2 <= count < len(groups):
        result['intrinsic_reason'] = 'Requires between 2 and n_evaluated-1 clusters after excluding noise.'
        return result
    result.update(silhouette=float(silhouette_score(subset, groups)),
                  davies_bouldin=float(davies_bouldin_score(subset, groups)),
                  calinski_harabasz=float(calinski_harabasz_score(subset, groups)), intrinsic_reason='')
    return result


def main():
    """Persist two schema hypotheses, unchanged author labels, and all failures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--names', type=Path, required=True)
    parser.add_argument('--source', type=Path, default=Path('tmp/task06-research/GDPC_release.py'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    values, truth = read_hypothesis(args.raw.read_bytes())
    names = args.names.read_text(encoding='utf-8')
    for text in ('0-20', '21-100', '101-200', '201-300', '301-400', '401-500', '501-600', 'above 600'):
        if text not in names:
            raise ValueError('UCI names file does not contain the documented eight PRP ranges.')
    args.output.mkdir(parents=True, exist_ok=False)
    for file in (args.raw, args.names, args.source):
        shutil.copyfile(file, args.output/file.name)
    root = Path(__file__).resolve().parents[1]
    source_paths = ['benchmarks/machine_prp_review.py', 'src/data.py', 'src/gdpc.py', 'src/dpc.py',
                    'src/kmeans.py', 'src/fcm.py', 'src/metrics.py', 'src/experiment_workflows.py',
                    'src/contracts.py', 'configs/paper_references.json']
    manifest = {'status': 'running', 'created_at': datetime.now(timezone.utc).isoformat(),
                'scope': 'supplemental source-based hypothesis; not confirmed paper reproduction',
                'paper_label_rule_verified': False, 'main_machine_status': 'blocked',
                'label_rule': {'source_url': SOURCE+'machine.names', 'upper_bounds': PRP_UPPER_BOUNDS.tolist(),
                               'intervals': ['0..20', '21..100', '101..200', '201..300', '301..400', '401..500', '501..600', '>600'],
                               'counts': PRP_COUNTS, 'meaning': 'UCI descriptive PRP histogram ranges, not an explicit classification target'},
                'sources': {file.name: {'sha256': hashlib.sha256(file.read_bytes()).hexdigest()}
                            for file in (args.raw, args.names, args.source)},
                'raw_url': SOURCE+'machine.data', 'environment': environment_info(),
                'seed': 42, 'dc': .106, 'baseline_k': 8,
                'design': '7 numeric predictors excluding PRP (six hardware + ERP); six hardware-only control. No parameter search.',
                'feature_warning': 'ERP is an estimated performance field correlated with PRP; seven-feature branch is a schema hypothesis, not a verified leakage-free paper protocol.',
                'intrinsic_policy': 'Exclude noise and report coverage; do not compare scores without considering coverage.',
                'source_sha256': {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in source_paths}}
    write_json(args.output/'manifest.json', manifest)
    write_json(args.output/'derived_labels.json', {'labels': truth.tolist(), 'verification': 'source-defined ranges; paper use unverified'})
    spec = importlib.util.spec_from_file_location('original_machine_gdpc', args.source)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    paper = json.loads((root/'configs/paper_references.json').read_text())['references']
    references = {(r['algorithm'], r['metric']): r['value'] for r in paper
                  if r['dataset'] == 'machine' and r['status'] == 'confirmed'}
    records = []
    try:
        for dimensions in (7, 6):
            columns = list(range(6)) + ([7] if dimensions == 7 else [])
            X, transformation = preprocess(values[:, columns])
            features = HARDWARE + (['ERP'] if dimensions == 7 else [])
            fingerprint = hashlib.sha256(X.tobytes()+truth.tobytes()).hexdigest()
            write_json(args.output/f'input_{dimensions}d.json', {'feature_columns': features,
                       'excluded_columns': ['VendorName', 'ModelName', 'PRP'] + ([] if dimensions == 7 else ['ERP']),
                       'preprocessing': transformation, 'fingerprint': fingerprint})
            np.savez_compressed(args.output/f'input_{dimensions}d.npz', X=X, derived_labels=truth)
            for algorithm in ('author_gdpc', 'gdpc', 'dpc', 'kmeans', 'fcm'):
                started = perf_counter()
                if algorithm == 'author_gdpc':
                    groups = original.grouping(X, .106)
                    core, boundary = original.density(groups)
                    predicted, centers = original.clustering(X, groups, core, boundary, .106)
                    labels = np.asarray(predicted, dtype=int)
                    metadata = {'center_indices': centers, 'positive_sentinel': len(centers)}
                else:
                    model = create_model(algorithm, .106, 8, seed=42)
                    labels = model.fit_predict(X)
                    metadata = model.result_.metadata
                elapsed = perf_counter()-started
                scores = evaluate_clustering(truth, labels)
                record = {'dimensions': dimensions, 'algorithm': algorithm, 'status': 'success',
                          'label_provenance': 'uci_documented_prp_ranges; paper use unverified',
                          'paper_match_status': 'hypothesis_validation', 'input_fingerprint': fingerprint,
                          'n_clusters': int(len(np.unique(labels[labels >= 0]))),
                          'n_noise': int(np.count_nonzero(labels == -1)), 'runtime_seconds': elapsed, **scores,
                          **intrinsic_metrics(X, labels)}
                reference_algorithm = 'gdpc' if algorithm == 'author_gdpc' else algorithm
                for metric in ('ari', 'nmi', 'homogeneity'):
                    reference = references[(reference_algorithm, metric)]
                    record[metric+'_paper'] = reference
                    record[metric+'_absolute_difference'] = abs(scores[metric]-reference)
                write_json(args.output/'predictions'/f'{dimensions}d_{algorithm}.json',
                           {'labels': labels.tolist(), 'metadata': metadata, 'input_fingerprint': fingerprint})
                records.append(record)
                pd.DataFrame(records).to_csv(args.output/'results.csv', index=False)
                print(dimensions, algorithm, scores, flush=True)
        manifest['status'] = 'complete'
    except Exception as error:
        manifest.update(status='error', reason=f'{type(error).__name__}: {error}')
        raise
    finally:
        write_json(args.output/'manifest.json', manifest)


if __name__ == '__main__':
    main()
