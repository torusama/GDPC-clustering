"""Prepared experiments 03/04; fitting requires an explicit CLI invocation."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist

from .config import get_dataset_config, get_experiment_config
from .data import load_dataset
from .experiment_workflows import create_model
from .experiments import run_clustering
from .tracking import tracking_run
from .utils import environment_info, write_json


def feature_distance_cutoff(X, quantile):
    """Select dc from positive feature distances, without accepting labels.

    The quantile is fixed before evaluation. Duplicate pairs are excluded;
    all-identical data has no positive cutoff and is rejected.
    """
    if not 0 < quantile < 1:
        raise ValueError('Distance quantile must be between zero and one.')
    distances = pdist(np.asarray(X, dtype=float))
    positive = distances[np.isfinite(distances) & (distances > 0)]
    if not len(positive):
        raise ValueError('No positive finite pairwise distances.')
    return float(np.quantile(positive, quantile))


def experiment_cases(experiment_id, config, data):
    """Yield declared model settings; paired ablations share the same X."""
    if experiment_id == '03':
        dc = (get_dataset_config(data.name)['paper_gdpc_dc']
              if data.name == 'zoo' else config['two_moons_dc'])
        return [('gdpc', float(ratio), dc) for ratio in config['core_ratios']]
    if experiment_id == '04':
        dc = feature_distance_cutoff(data.X, config['gdpc_dc_quantile'])
        return [(algorithm, .7, dc) for algorithm in config['algorithms']]
    raise ValueError('Only experiments 03 and 04 are supported.')


def run_supplemental(experiment_id, output, mode='disabled'):
    """Run a prepared design into a new directory, retaining labels and provenance.

    Fit time excludes evaluation, plotting and tracking. Labels supply known k
    only to baselines. GDPC and dc selection receive features alone. This is a
    single-seed sensitivity study, not a statistical robustness claim.
    """
    if experiment_id not in ('03', '04'):
        raise ValueError('Only experiments 03 and 04 are supported.')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    config = get_experiment_config(experiment_id)
    root = Path(__file__).resolve().parents[1]
    from .notebook_evidence import capture_measurement_source
    notebook_name = ('03_ablation_study.ipynb' if experiment_id == '03'
                     else '04_new_dataset.ipynb')
    source_hashes = capture_measurement_source(
        output, root, notebook_name=notebook_name, config=config)
    import subprocess
    revision = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root,
                              capture_output=True, text=True)
    manifest = {'experiment_id': experiment_id, 'created_at': datetime.now(timezone.utc).isoformat(),
                'status': 'running', 'config': config, 'environment': environment_info(),
                'tracking_mode': mode, 'datasets': {},
                'source_sha256': source_hashes,
                'git_commit': revision.stdout.strip() if revision.returncode == 0 else None}
    write_json(output/'manifest.json', manifest)
    records = []
    try:
        with tracking_run(f'experiment-{experiment_id}-{output.name}', config, mode=mode) as run:
            for name in config['datasets']:
                options = {'offline': True, 'preprocessing': 'minmax'}
                if name == 'two_moons':
                    options.update(n_samples=config['two_moons_n_samples'],
                                   noise=config['two_moons_noise'], random_state=config['random_state'],
                                   shuffle=True)
                data = load_dataset(name, **options)
                manifest['datasets'][name] = data.metadata
                k = len(np.unique(data.y))
                predictions = []
                for algorithm, ratio, dc in experiment_cases(experiment_id, config, data):
                    model = create_model(algorithm, dc, k, seed=config['random_state'], core_ratio=ratio)
                    record = run_clustering(model, data)
                    record.update(algorithm=algorithm, status='success', dc=dc,
                                  core_ratio=ratio if algorithm == 'gdpc' else None,
                                  known_k=None if algorithm == 'gdpc' else k,
                                  dataset_fingerprint=data.metadata['dataset_fingerprint'],
                                  n_samples=len(data.X), n_features=data.X.shape[1],
                                  seed=config['random_state'])
                    for key in ('n_core_groups', 'n_boundary_groups', 'density_threshold'):
                        record[key] = model.result_.metadata.get(key)
                    stem = f'{name}_{algorithm}_{ratio:g}'
                    write_json(output/'predictions'/f'{stem}.json', {
                        'labels': model.result_.labels.tolist(), 'metadata': model.result_.metadata,
                        'dataset_fingerprint': data.metadata['dataset_fingerprint']})
                    record['prediction_ref'] = f'predictions/{stem}.json'
                    records.append(record)
                    pd.DataFrame(records).to_csv(output/'measured_results.csv', index=False)
                    predictions.append((algorithm, model.result_.labels))
                if experiment_id == '04':
                    plot_iris(data, predictions, output)
            frame = pd.DataFrame(records)
            if experiment_id == '03':
                reference = frame[frame.core_ratio == config['reference_ratio']].set_index('dataset')
                for metric in ('acc', 'ari', 'nmi', 'homogeneity'):
                    frame[f'{metric}_delta_from_reference'] = frame[metric] - frame.dataset.map(reference[metric])
            filename = 'ablation_study.csv' if experiment_id == '03' else 'new_dataset.csv'
            frame.to_csv(output/filename, index=False)
            plot_scores(frame, experiment_id, output)
            manifest['status'] = 'complete'
            write_json(output/'manifest.json', manifest)
            if run is not None:
                import wandb
                run.log({'results': wandb.Table(dataframe=frame)})
                manifest['tracking_run_id'] = run.id
                write_json(output/'manifest.json', manifest)
                artifact = wandb.Artifact(f'experiment-{experiment_id}-{output.name}', type='experiment-evidence')
                artifact.add_dir(str(output))
                run.log_artifact(artifact)
        manifest['status'] = 'complete'
    except Exception as error:
        manifest.update(status='error', reason=f'{type(error).__name__}: {error}')
        raise
    finally:
        write_json(output/'manifest.json', manifest)
    return frame


def plot_scores(frame, experiment_id, output):
    """Save measured quality/count plots after fitting has completed."""
    import matplotlib.pyplot as plt
    if experiment_id == '03':
        fig, axes = plt.subplots(2, 2, figsize=(11, 7), squeeze=False)
        for column, (name, rows) in enumerate(frame.groupby('dataset', sort=False)):
            for metric in ('acc', 'ari', 'nmi', 'homogeneity'):
                axes[0, column].plot(rows.core_ratio, rows[metric], marker='o', label=metric)
            for metric in ('n_clusters', 'n_core_groups', 'n_boundary_groups', 'n_noise'):
                axes[1, column].plot(rows.core_ratio, rows[metric], marker='o', label=metric)
            for ax in axes[:, column]:
                ax.set(title=name, xlabel='core_ratio')
                ax.axvline(.7, color='gray', linestyle=':')
                ax.legend(fontsize=8)
        filename = 'ablation_study.png'
    else:
        fig, ax = plt.subplots(figsize=(9, 5))
        frame.set_index('algorithm')[['acc', 'ari', 'nmi', 'homogeneity']].plot.bar(ax=ax)
        ax.set(title='Iris: clustering on all four scaled features', ylabel='Score')
        filename = 'new_dataset_comparison.png'
    fig.tight_layout()
    fig.savefig(output/filename, dpi=160)
    plt.close(fig)


def plot_iris(data, predictions, output):
    """Project to PCA only for display after clustering on all four features."""
    import matplotlib.pyplot as plt
    from sklearn.decomposition import PCA
    coordinates = PCA(n_components=2).fit_transform(data.X)
    fig, axes = plt.subplots(1, 5, figsize=(17, 3))
    for ax, (name, labels) in zip(axes, [('truth (evaluation only)', data.y)] + predictions):
        ax.scatter(*coordinates.T, c=labels, s=14, cmap='tab10')
        ax.set(title=name, xlabel='PC1', ylabel='PC2')
    fig.tight_layout()
    fig.savefig(output/'iris_pca.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('experiment', choices=['03', '04'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--tracking', choices=['disabled', 'offline'], default='disabled')
    args = parser.parse_args()
    run_supplemental(args.experiment, args.output, args.tracking)
