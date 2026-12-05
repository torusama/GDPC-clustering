"""Independent checks for DPC distances, propagation and tie policy."""
import numpy as np
import pytest
from src.dpc import DPC


def test_density_and_propagation():
    X = np.array([[0.], [.1], [.2], [5.], [5.1], [5.2]])
    model = DPC(.3, 2)
    labels = model.fit_predict(X)
    assert len(set(labels[:3])) == len(set(labels[3:])) == 1
    assert labels[0] != labels[3]
    assert model.result_.metadata['rho'] == [2] * 6
    np.testing.assert_array_equal(labels, model.fit_predict(X))


def test_singleton_and_duplicates():
    assert DPC(.1, 1).fit_predict([[0.]]).tolist() == [0]
    labels = DPC(.1, 2).fit_predict([[0.], [0.], [0.]])
    assert np.all(labels >= 0)
    assert len(set(labels)) == 2


@pytest.mark.parametrize('dc', [0, -1, float('nan'), float('inf')])
def test_invalid_threshold(dc):
    with pytest.raises(ValueError):
        DPC(dc, 2)


def test_invalid_fit_resets_result():
    model = DPC(.2, 1).fit([[0.]])
    with pytest.raises(ValueError):
        model.fit([])
    assert model.result_ is None
