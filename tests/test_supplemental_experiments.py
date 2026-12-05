"""Verify deferred designs without executing the pending benchmarks."""

from types import SimpleNamespace
import json

import numpy as np
import pytest

from src.config import get_experiment_config
from src.supplemental_experiments import experiment_cases, feature_distance_cutoff, run_supplemental
from src import supplemental_experiments as supplemental


def test_distance_rule_ignores_duplicates_and_rejects_degenerate_data():
    # Positive distances are 1, 3, 1, 3, 2: median 2, zeros excluded.
    X = np.array([[0.], [0.], [1.], [3.]])
    assert feature_distance_cutoff(X, .5) == 2
    for quantile in (0, 1, float('nan')):
        with pytest.raises(ValueError):
            feature_distance_cutoff(X, quantile)
    with pytest.raises(ValueError, match='No positive'):
        feature_distance_cutoff(np.zeros((3, 2)), .02)


def test_iris_cutoff_is_independent_of_truth_labels():
    config = get_experiment_config('04')
    data = SimpleNamespace(name='iris', X=np.array([[0.], [.2], [.8], [1.]]), y=[0, 0, 1, 1])
    before = experiment_cases('04', config, data)
    data.y = [7, 8, 9, 10]
    assert experiment_cases('04', config, data) == before
    assert {case[0] for case in before} == {'gdpc', 'dpc', 'kmeans', 'fcm'}
    assert len({case[2] for case in before}) == 1


def test_ablation_changes_only_core_ratio():
    config = get_experiment_config('03')
    cases = experiment_cases('03', config, SimpleNamespace(name='two_moons'))
    assert [case[1] for case in cases] == [.3, .5, .7, .9, 1.]
    assert {case[2] for case in cases} == {.1}
    assert config['reference_ratio'] in config['core_ratios']


def test_existing_output_is_preserved_before_loading_or_fitting(tmp_path):
    evidence = tmp_path/'manifest.json'
    evidence.write_bytes(b'original evidence')
    with pytest.raises(FileExistsError):
        run_supplemental('04', tmp_path)
    assert evidence.read_bytes() == b'original evidence'


def test_ablation_runner_keeps_paired_data_and_exports_deltas(tmp_path, monkeypatch):
    config = get_experiment_config('03')
    datasets = {name: SimpleNamespace(name=name, X=np.array([[0.], [1.]]),
                                     y=np.array([0, 1]), metadata={'dataset_fingerprint': name})
                for name in config['datasets']}
    monkeypatch.setattr(supplemental, 'load_dataset', lambda name, **kw: datasets[name])
    observed = []

    def model_factory(algorithm, dc, k, seed, core_ratio):
        return SimpleNamespace(ratio=core_ratio, result_=SimpleNamespace(
            labels=np.array([0, 1]), metadata={'n_core_groups': 2, 'n_boundary_groups': 0}))

    def measure(model, data):
        observed.append((data.name, id(data.X)))
        return dict(dataset=data.name, acc=model.ratio, ari=model.ratio, nmi=model.ratio,
                    homogeneity=model.ratio, runtime_seconds=.01, n_clusters=2, n_noise=0)

    monkeypatch.setattr(supplemental, 'create_model', model_factory)
    monkeypatch.setattr(supplemental, 'run_clustering', measure)
    monkeypatch.setattr(supplemental, 'plot_scores', lambda *args: None)
    output = tmp_path/'new-run'
    frame = run_supplemental('03', output)
    assert len(frame) == 10
    assert all(len({identity for name, identity in observed if name == dataset}) == 1
               for dataset in datasets)
    assert np.allclose(frame.loc[frame.core_ratio == .7, 'ari_delta_from_reference'], 0)
    assert np.allclose(frame.loc[frame.core_ratio == .3, 'ari_delta_from_reference'], -.4)
    assert len(list((output/'predictions').glob('*.json'))) == 10
    assert json.loads((output/'manifest.json').read_text())['status'] == 'complete'
    assert (output/'ablation_study.csv').exists()


def test_failure_is_recorded_without_claiming_completion(tmp_path, monkeypatch):
    def missing_data(*args, **kwargs):
        raise OSError('cached data missing')

    monkeypatch.setattr(supplemental, 'load_dataset', missing_data)
    output = tmp_path/'failed-run'
    with pytest.raises(OSError, match='cached data missing'):
        run_supplemental('04', output)
    manifest = json.loads((output/'manifest.json').read_text())
    assert manifest['status'] == 'error'
    assert 'cached data missing' in manifest['reason']
    assert not (output/'new_dataset.csv').exists()
