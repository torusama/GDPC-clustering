"""Smoke tests for the shared scaffold; not algorithm correctness tests."""

import numpy as np
import pytest
from src.config import get_dataset_config, get_experiment_config, PROJECT_ROOT
from src.contracts import DatasetBundle, ClusteringResult, BaseClusterer, validate_features
from src.gdpc import GDPC
from src.dpc import DPC
from src.kmeans import KMeansClusterer
from src.fcm import FCM
from src.data import load_dataset
from src.tracking import tracking_run, log_metrics
from src.utils import write_csv, write_json, set_seed
from src.experiments import run_clustering


def test_configs():
    config = get_experiment_config("01")
    assert len(config["datasets"]) == 8
    assert get_dataset_config("zoo")["paper_gdpc_dc"] == 0.718
    assert get_dataset_config("pendigits")["verification_status"] == "verified"
    assert get_dataset_config("pendigits")["paper_match_status"] == "reproduction_with_deviation"
    assert get_dataset_config("pendigits")["expected_shape"]["n_samples"] == 10992
    assert get_dataset_config("machine")["verification_status"] == "blocked"
    assert get_experiment_config("02")["sample_sizes"] == [2000, 4000, 6000, 8000, 10000]
    assert (PROJECT_ROOT / "paper/paper.pdf").is_file()


def test_contracts():
    data = DatasetBundle("demo", [[0, 1], [2, 3]], [1, 0])
    assert data.X.shape == (2, 2)
    result = ClusteringResult(np.array([1, -1, 0, 1]))
    assert (result.n_clusters, result.n_noise) == (2, 1)
    with pytest.raises(ValueError):
        DatasetBundle("bad", [[0, 1]], [1, 2])
    with pytest.raises(ValueError):
        validate_features([[float("nan")]])
    with pytest.raises(ValueError):
        ClusteringResult(np.array([-2]))


@pytest.mark.parametrize("model", [GDPC(0.2), DPC(0.2, 2), KMeansClusterer(2), FCM(2)])
def test_algorithm_constructor_contract(model):
    assert isinstance(model, BaseClusterer)
    assert model.result_ is None


def test_dataset_registry():
    with pytest.raises(KeyError):
        load_dataset("unknown_dataset")


def test_disabled_tracking():
    with tracking_run("base-smoke", {}, mode="disabled") as run:
        assert run is None
        log_metrics(run, {"acc": 0.5})


def test_serialization(tmp_path):
    assert write_json(tmp_path / "test.json", {"x": 1}).is_file()
    path = write_csv(tmp_path / "test.csv", [{"x": 1}], ["x"])
    assert path.read_text().splitlines() == ["x", "1"]


def test_seed():
    set_seed(42)
    a = np.random.random(3)
    set_seed(42)
    assert np.array_equal(a, np.random.random(3))


def test_experiment_contract_without_labels():
    class Demo(BaseClusterer):
        def fit(self, X):
            self.result_ = ClusteringResult(np.zeros(len(X), dtype=int))
            return self
    result = run_clustering(Demo(), DatasetBundle("demo", [[1], [2]]))
    assert result["n_clusters"] == 1 and result["runtime_seconds"] >= 0
