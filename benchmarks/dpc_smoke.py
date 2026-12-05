"""Run exact DPC at the configured Two Moons sizes without tracking services."""

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path

import matplotlib.pyplot as plt

from src.config import get_experiment_config
from src.data import load_dataset
from src.dpc import DPC
from src.experiments import run_clustering
from src.utils import environment_info, write_csv, write_json
from src.visualization import plot_dpc_decision_graph


# run one measured fit per size and preserve its configuration and diagnostics.
def main() -> None:
    """Write smoke CSV, manifest and a decision graph to a new output directory.

    Uses the existing runtime data settings and run_clustering timer. This is
    a one-pass scalability smoke check, not the five-repeat DPC/GDPC experiment.
    Peak memory is left unmeasured rather than inferred from process estimates.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sizes', nargs='+', type=int)
    parser.add_argument('--distance-mode', choices=['rowwise', 'full'], default='rowwise')
    parser.add_argument('--output', type=Path)
    arguments = parser.parse_args()
    config = get_experiment_config('02')
    sizes = config['sample_sizes']
    if arguments.sizes is not None:
        sizes = arguments.sizes
    if not sizes or any(size < 2 for size in sizes):
        parser.error('Every sample count must be at least two.')
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    output = arguments.output
    if output is None:
        output = Path('results/dpc_validation') / run_id
    output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve().parents[1] / 'src' / 'dpc.py'
    manifest = {
        'run_id': run_id,
        'purpose': 'one-pass DPC scalability smoke; not experiment 02',
        'configuration': config,
        'sample_sizes': sizes,
        'distance_mode': arguments.distance_mode,
        'environment': environment_info(),
        'dpc_source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'peak_memory': 'not measured',
        'warmup_runs': 0,
        'measured_repetitions': 1,
        'datasets': {},
        'diagnostics': {},
    }
    records = []
    for size in sizes:
        dataset = load_dataset(
            'two_moons', n_samples=size, noise=config['noise'],
            random_state=config['random_state'], shuffle=config['shuffle'],
            preprocessing=config['preprocessing'],
        )
        model = DPC(config['dc'], 2, arguments.distance_mode)
        record = run_clustering(model, dataset)
        record.update(n_samples=size, n_features=dataset.X.shape[1],
                      distance_mode=arguments.distance_mode, status='success')
        records.append(record)
        manifest['datasets'][str(size)] = dataset.metadata
        policies = model.result_.metadata.copy()
        for key in ['rho', 'delta', 'gamma', 'parent_indices', 'density_order']:
            policies.pop(key)
        manifest['diagnostics'][str(size)] = policies
        print(f"{size} samples: {record['runtime_seconds']:.6f} s; "
              f"clusters={record['n_clusters']}; ARI={record['ari']:.6f}", flush=True)
    write_csv(output / 'smoke.csv', records, records[0].keys())
    example = DPC(0.25, 2).fit(
        [[0.0], [0.1], [0.2], [0.3], [0.4], [5.0], [5.1], [5.2], [5.4]],
    )
    figure, axes = plot_dpc_decision_graph(
        example.result_, output / 'decision_graph.png', color_by_cluster=True,
    )
    plt.close(figure)
    manifest['decision_graph_example'] = example.result_.metadata
    write_json(output / 'manifest.json', manifest)
    print(f'Artifacts: {output}', flush=True)


if __name__ == '__main__':
    main()
