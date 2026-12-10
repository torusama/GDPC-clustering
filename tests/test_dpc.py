"""Independent mathematical, policy and integration checks for exact DPC."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

from src import dpc
from src.contracts import BaseClusterer, ClusteringResult, DatasetBundle
from src.dpc import DPC, compute_distance_matrix
from src.visualization import plot_dpc_decision_graph


# compare every intermediate value with a manually worked example.
@pytest.mark.parametrize('mode', ['rowwise', 'full'])
def test_worked_example(mode):
    model = DPC(1.5, 2, distance_mode=mode)
    assert model.fit([[0.0], [1.0], [2.0], [10.0]]) is model
    result = model.result_
    assert result.metadata['rho'] == [1, 2, 1, 0]
    assert result.metadata['delta'] == [1, 9, 1, 8]
    assert result.metadata['parent_indices'] == [1, -1, 1, 2]
    assert result.metadata['gamma'] == [1, 18, 1, 0]
    assert result.metadata['density_order'] == [1, 0, 2, 3]
    assert result.metadata['center_indices'] == [1, 0]
    assert result.labels.tolist() == [1, 0, 0, 0]
    np.testing.assert_array_equal(result.centers, [[1.0], [0.0]])
    json.dumps(result.metadata, allow_nan=False)


# verify known Euclidean lengths and the complete matrix contract.
def test_distance_matrix():
    features = np.array([[0, 0], [3, 4], [0, 4], [0, 0]])
    distances = compute_distance_matrix(features)
    expected = [[0, 5, 4, 0], [5, 0, 3, 5], [4, 3, 0, 4], [0, 5, 4, 0]]
    np.testing.assert_allclose(distances, expected)
    assert distances.shape == (4, 4)
    assert np.all(distances >= 0)
    np.testing.assert_array_equal(distances, distances.T)
    np.testing.assert_array_equal(distances.diagonal(), np.zeros(4))


# check distances against an independent feature-coordinate calculation.
def test_distances_against_reference():
    features = np.random.default_rng(42).normal(size=(7, 5))
    expected = np.empty((7, 7))
    for first in range(7):
        for second in range(7):
            difference = features[first] - features[second]
            expected[first, second] = np.sqrt(np.sum(difference ** 2))
    np.testing.assert_allclose(compute_distance_matrix(features), expected)


# enforce strict cutoff boundaries while counting distinct duplicate samples.
@pytest.mark.parametrize('mode', ['rowwise', 'full'])
def test_density_boundary_and_duplicates(mode):
    result = DPC(1.0, 1, mode).fit([[0.0], [0.0], [1.0], [3.0]]).result_
    assert result.metadata['rho'] == [1, 1, 0, 0]
    assert result.metadata['parent_indices'] == [-1, 0, 0, 2]


# pin distance ties to density rank even when input-index order differs.
def test_parent_ties_follow_density_rank():
    result = DPC(0.3, 1).fit([[-1.0], [1.0], [0.0], [1.1], [1.2]]).result_
    assert result.metadata['density_order'] == [1, 3, 4, 0, 2]
    assert result.metadata['parent_indices'][2] == 1
    assert result.metadata['parent_indices'][3] == 1
    assert result.metadata['rho'][1] == result.metadata['rho'][3]


# prove every parent chain is acyclic and ends at the designated root.
@pytest.mark.parametrize('features', [np.zeros((8, 3)), np.arange(12).reshape(6, 2)])
def test_parent_chain_invariants(features):
    result = DPC(0.1, 3).fit(features).result_
    order = result.metadata['density_order']
    parents = result.metadata['parent_indices']
    root = order[0]
    assert parents[root] == -1
    for index in order[1:]:
        assert 0 <= parents[index] < len(features)
        assert order.index(parents[index]) < order.index(index)
        visited = set()
        current = index
        while current != root:
            assert current not in visited
            visited.add(current)
            current = parents[current]


# preserve center labels and inherit labels only along the parent tree.
def test_density_and_propagation():
    features = np.array([[0.0], [0.1], [0.2], [5.0], [5.1], [5.2]])
    model = DPC(0.3, 2)
    labels = model.fit_predict(features)
    assert len(set(labels[:3])) == len(set(labels[3:])) == 1
    assert labels[0] != labels[3]
    result = model.result_
    assert result.metadata['rho'] == [2] * 6
    centers = result.metadata['center_indices']
    np.testing.assert_array_equal(labels[centers], [0, 1])
    for index, parent in enumerate(result.metadata['parent_indices']):
        if index not in centers:
            assert labels[index] == labels[parent]
    np.testing.assert_array_equal(labels, model.fit_predict(features))


# demonstrate that DPC propagation can differ from nearest-center assignment.
def test_parent_assignment_is_not_nearest_center():
    features = np.array([[0.0], [10.0], [9.0], [8.0], [7.0], [6.0], [5.0], [4.0]])
    result = DPC(0.1, 2).fit(features).result_
    assert result.metadata['center_indices'] == [0, 1]
    assert result.labels.tolist() == [0, 1, 1, 1, 1, 1, 1, 1]
    distances = np.abs(features - result.centers.T)
    nearest_labels = distances.argmin(axis=1)
    assert nearest_labels[-1] == 0
    assert result.labels[-1] == 1


# pin gamma ties to density then index and always include the designated root.
def test_center_ranking():
    model = DPC(0.1, 3)
    centers = model._select_centers(np.array([1, 2, 2, 0]), np.array([4, 4, 4, 0]), 3)
    assert centers.tolist() == [3, 1, 2]


# handle singleton, identical, constant and zero-density inputs deterministically.
@pytest.mark.parametrize('features,cutoff', [([[0.0]], 0.1), (np.zeros((4, 2)), 0.1),
                                          ([[0, 7], [2, 7], [4, 7]], 0.1)])
def test_degenerate_inputs(features, cutoff):
    for count in [1, len(features)]:
        result = DPC(cutoff, count).fit(features).result_
        assert result.n_clusters == count
        assert np.issubdtype(result.labels.dtype, np.integer)
        assert np.all(result.labels >= 0)
        assert result.metadata['center_indices'][0] == 0
        assert len(set(result.metadata['center_indices'])) == count
    result = DPC(cutoff, 1).fit(features).result_
    if len(features) == 1:
        assert result.metadata['delta'] == [0.0]


# reject malformed cutoff values with a consistent validation error.
@pytest.mark.parametrize('cutoff', [0, -1, np.nan, np.inf, True, None, '0.1', [0.1], 1j])
def test_invalid_threshold(cutoff):
    with pytest.raises(ValueError):
        DPC(cutoff, 2)


# reject noninteger, boolean and nonpositive cluster counts.
@pytest.mark.parametrize('count', [0, -1, 1.5, True, np.bool_(False), None, '2', np.nan])
def test_invalid_cluster_count(count):
    with pytest.raises(ValueError):
        DPC(0.1, count)


# reject unknown distance modes explicitly.
def test_invalid_distance_mode():
    with pytest.raises(ValueError, match='distance_mode'):
        DPC(0.1, 1, 'approximate')


# clear stale results when fitting malformed data after a successful fit.
@pytest.mark.parametrize('features', [[], [[]], [1, 2], [[[0]]], [[np.nan]], [[np.inf]], [['bad']]])
def test_invalid_fit_resets_result(features):
    model = DPC(0.2, 1).fit([[0.0]])
    with pytest.raises(ValueError):
        model.fit(features)
    assert model.result_ is None
    with pytest.raises(ValueError):
        compute_distance_matrix(features)


# reject a cluster count larger than the dataset.
def test_too_many_clusters():
    with pytest.raises(ValueError, match='sample count'):
        DPC(0.1, 3).fit([[0.0], [1.0]])


# reject finite feature values whose Euclidean distances overflow.
@pytest.mark.parametrize('mode', ['rowwise', 'full'])
def test_distance_overflow(mode):
    with pytest.raises(ValueError, match='overflow'):
        DPC(0.1, 1, mode).fit([[1e308], [-1e308]])


# compare all diagnostics across modes for varied dimensions and degeneracies.
@pytest.mark.parametrize('features', [np.zeros((5, 2)), [[0.0]], [[0], [1], [2], [10]],
                                    np.random.default_rng(42).normal(size=(21, 1)),
                                    np.random.default_rng(42).normal(size=(15, 30))])
def test_distance_mode_equivalence(features):
    count = min(3, len(features))
    rowwise = DPC(1.5, count, 'rowwise').fit(features).result_
    full = DPC(1.5, count, 'full').fit(features).result_
    np.testing.assert_array_equal(rowwise.labels, full.labels)
    np.testing.assert_array_equal(rowwise.centers, full.centers)
    assert rowwise.n_clusters == full.n_clusters
    for key in ['rho', 'delta', 'gamma', 'parent_indices', 'density_order', 'center_indices']:
        np.testing.assert_allclose(rowwise.metadata[key], full.metadata[key])


# ensure the default mode never asks scipy for a full pairwise matrix.
def test_rowwise_memory_contract(monkeypatch):
    original_cdist = dpc.cdist
    calls = []

    # record distance operand shapes before delegating to scipy.
    def record_distances(first, second, **options):
        calls.append((first.shape, second.shape))
        return original_cdist(first, second, **options)

    monkeypatch.setattr(dpc, 'cdist', record_distances)
    DPC(0.3, 2).fit(np.arange(40).reshape(20, 2))
    assert calls
    assert all(first[0] == 1 for first, second in calls)


# keep caller features and previously returned labels independent of model state.
def test_input_and_output_immutability():
    features = np.array([[0.0], [1.0], [2.0], [10.0]])
    original = features.copy()
    features.setflags(write=False)
    model = DPC(1.5, 2)
    labels = model.fit_predict(features)
    labels[:] = 99
    np.testing.assert_array_equal(features, original)
    assert np.all(model.result_.labels < 2)
    assert not np.shares_memory(model.result_.centers, features)


# guard against silently assigning labels when a parent chain is unresolved.
def test_unresolved_parent_raises():
    with pytest.raises(RuntimeError, match='unresolved'):
        DPC(0.1, 1)._assign_labels(np.array([0, 1]), np.array([-1, -1]), np.array([0]))


# plot existing diagnostics and verify exact coordinates without another fit.
@pytest.mark.parametrize('features', [[[0.0]], np.zeros((4, 2)), [[0], [1], [2], [10]]])
def test_decision_graph(features, tmp_path, monkeypatch):
    model = DPC(1.5, min(2, len(features))).fit(features)
    before = json.dumps(model.result_.metadata)

    # fail immediately if plotting attempts to rerun clustering.
    def unexpected_fit(*args, **kwargs):
        raise AssertionError('Plotting must not fit the model.')

    monkeypatch.setattr(DPC, 'fit', unexpected_fit)
    output = tmp_path / 'nested' / 'decision.png'
    figure, axes = plot_dpc_decision_graph(model.result_, output, True, True)
    expected = np.column_stack([model.result_.metadata['rho'], model.result_.metadata['delta']])
    np.testing.assert_array_equal(axes.collections[0].get_offsets(), expected)
    centers = model.result_.metadata['center_indices']
    np.testing.assert_array_equal(axes.collections[1].get_offsets(), expected[centers])
    assert len(axes.texts) == len(features)
    assert 'rho' in axes.get_xlabel()
    assert 'delta' in axes.get_ylabel()
    assert axes.get_legend() is not None
    assert output.is_file() and output.stat().st_size > 0
    assert json.dumps(model.result_.metadata) == before
    plt.close(figure)


# avoid unreadable sample-index annotations on large decision graphs.
def test_large_graph_skips_annotations():
    result = DPC(1.0, 2).fit(np.zeros((101, 2))).result_
    figure, axes = plot_dpc_decision_graph(result, annotate=True)
    assert not axes.texts
    plt.close(figure)


# reject missing fitted diagnostics before creating a figure.
def test_decision_graph_requires_dpc_result():
    with pytest.raises(ValueError):
        plot_dpc_decision_graph(None)
    with pytest.raises(ValueError):
        plot_dpc_decision_graph(ClusteringResult(np.array([0])))


# run the shared model factory, dataset loader, timer and metrics on Iris.
def test_iris_integration(tmp_path):
    from src.config import get_experiment_config
    from src.data import load_dataset
    from src.experiment_workflows import create_model
    from src.experiments import run_clustering

    dataset = load_dataset('iris', cache_dir=tmp_path)
    assert isinstance(dataset, DatasetBundle)
    assert dataset.X.shape == (150, 4)
    model = create_model('dpc', 0.1, 3)
    assert isinstance(model, BaseClusterer)
    record = run_clustering(model, dataset)
    assert isinstance(model.result_, ClusteringResult)
    assert record['n_clusters'] == 3
    assert record['n_noise'] == 0
    assert record['runtime_seconds'] > 0
    for metric in ['acc', 'ari', 'nmi', 'homogeneity']:
        assert np.isfinite(record[metric])
    assert get_experiment_config('02')['dc'] == 0.1
    for notebook in ['01_clustering_performance.py', '02_runtime_comparison.py', '04_new_dataset.py']:
        path = Path(__file__).resolve().parents[1] / 'benchmarks' / 'legacy_marimo' / notebook
        compile(path.read_text(encoding='utf-8'), str(path), 'exec')
