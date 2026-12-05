"""Run the original GDPC functions in a separate interpreter for verification."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from time import perf_counter
from datetime import datetime, timezone

import numpy as np

from src.config import get_dataset_config
from src.data import load_dataset
from src.metrics import evaluate_clustering
from src.utils import environment_info, write_json


# publish stage boundaries without instrumenting or changing author functions.
def save_progress(path, stage, details=None):
    """Atomically write a small progress snapshot for the supervising process."""
    if path is None:
        return
    state = {'stage': stage, 'updated_at': datetime.now(timezone.utc).isoformat()}
    if details:
        state.update(details)
    temporary = Path(str(path) + '.tmp')
    write_json(temporary, state)
    temporary.replace(path)


# invoke the unchanged author functions on the same verified feature matrix.
def main():
    """Save original-function results, errors and source identity for one dataset.

    Adapter changes only I/O: load validated X through the team loader and call
    grouping, density and clustering directly. The interactive hardcoded main
    block is not used. Author labels and functions are never patched.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', required=True)
    parser.add_argument('--source', type=Path, default=Path('tmp/task06-research/GDPC_release.py'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--progress', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f'Refusing to overwrite an existing result: {args.output}')
    source = args.source.resolve()
    record = {'dataset': args.dataset, 'implementation': 'author_functions_adapter',
              'source_url': 'https://github.com/yongbiaoLi/GDPC/blob/28b118fdb85e9f72782cf83669fba4602bfd5020/GDPC_release.py',
              'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'adapter_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'perpy_version': '0.1.14', 'environment': environment_info(),
              'adapter_policy': 'original functions, bypass interactive I/O; no algorithm edits'}
    try:
        save_progress(args.progress, 'loading')
        dataset = load_dataset(args.dataset, offline=True)
        config = get_dataset_config(args.dataset)
        spec = importlib.util.spec_from_file_location('original_gdpc', source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        stage_start = perf_counter()
        save_progress(args.progress, 'grouping', {'n_samples': len(dataset.X), 'n_features':dataset.X.shape[1]})
        start = perf_counter()
        groups = module.grouping(dataset.X, config['paper_gdpc_dc'])
        grouping_seconds = perf_counter() - start
        save_progress(args.progress, 'density', {'grouping_seconds': grouping_seconds,'n_groups':len(groups)})
        start = perf_counter()
        core, boundary = module.density(groups)
        density_seconds = perf_counter() - start
        core_count = len(core)
        boundary_count = len(boundary)
        save_progress(args.progress, 'clustering', {'grouping_seconds':grouping_seconds,
            'density_seconds':density_seconds,'n_groups':len(groups),
            'n_core_groups':core_count,'n_boundary_groups':boundary_count})
        start = perf_counter()
        labels, centers = module.clustering(dataset.X, groups, core, boundary, config['paper_gdpc_dc'])
        clustering_seconds = perf_counter() - start
        elapsed = grouping_seconds + density_seconds + clustering_seconds
        record['phase_seconds'] = {'grouping':grouping_seconds,'density':density_seconds,'clustering':clustering_seconds}
        record['runtime_scope'] = 'sum of unchanged original function calls; progress writes and evaluation excluded'
        labels = np.asarray(labels, dtype=int)
        record.update(status='success', runtime_seconds=elapsed, n_samples=len(dataset.X),
                      n_features=dataset.X.shape[1], labels=labels.tolist(), center_indices=centers,
                      n_core_groups=core_count, n_boundary_groups=boundary_count,
                      n_clusters=int(len(np.unique(labels[labels >= 0]))),
                      n_noise=int(np.count_nonzero(labels == -1)),
                      dataset_fingerprint=dataset.metadata['dataset_fingerprint'],
                      paper_match_status=dataset.metadata['paper_match_status'])
        record.update(evaluate_clustering(dataset.y, labels))
        from perpy import clustering as original_metrics
        record['perpy_metrics'] = {'ari': float(original_metrics.ARI(dataset.y, labels)),
                                  'nmi': float(original_metrics.NMI(dataset.y, labels)),
                                  'homogeneity': float(original_metrics.Homogeneity(dataset.y, labels))}
    except Exception as error:
        record.update(status='error', reason=f'{type(error).__name__}: {error}')
    write_json(args.output, record)
    save_progress(args.progress, record['status'], {'runtime_seconds': record.get('runtime_seconds'),
        'reason':record.get('reason','')})
    print(args.dataset, record['status'], record.get('runtime_seconds'), flush=True)


if __name__ == '__main__':
    main()
