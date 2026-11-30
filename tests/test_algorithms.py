import numpy as np
import pytest
from src.gdpc import GDPC
from src.fcm import FCM
from src.kmeans import KMeansClusterer
from src.metrics import evaluate_clustering, relative_error


def test_gdpc_density_example():
    X=np.concatenate([np.full((size,1),10*i) for i,size in enumerate([5,4,4,3,3,3,2,1])])
    result=GDPC(.1).fit(X).result_
    assert result.metadata['density_threshold']==2
    assert result.metadata['n_core_groups']==6
    assert result.metadata['n_boundary_groups']==2


def test_gdpc_singletons_and_exact_boundary():
    assert GDPC(1).fit_predict([[0.],[1.]]).tolist()==[-1,-1]
    assert GDPC(.1).fit_predict([[0.],[0.]]).tolist()==[0,0]


@pytest.mark.parametrize('model',[FCM(2),KMeansClusterer(2),GDPC(.3)])
def test_two_separated_clouds(model):
    X=np.array([[0.],[.01],[.02],[5.],[5.01],[5.02]])
    a=model.fit_predict(X)
    assert evaluate_clustering([0,0,0,1,1,1],a)['ari']==1
    np.testing.assert_array_equal(a,model.fit_predict(X))


def test_fcm_membership_and_objective():
    result=FCM(2).fit([[0.],[.01],[4.],[4.1]]).result_
    np.testing.assert_allclose(np.asarray(result.metadata['membership']).sum(axis=1),1)
    assert np.all(np.diff(result.metadata['objective_history'])<=1e-8)
    result=FCM(2).fit([[0.],[0.]]).result_
    np.testing.assert_allclose(result.metadata['membership'],.5)


def test_metrics_noise_matching():
    assert evaluate_clustering(['a','a','b','b'],[5,5,9,9])['acc']==1
    assert evaluate_clustering([0,0,1,1],[0,-1,1,-1])['acc']==.5
    assert evaluate_clustering([0,1],[-1,-1])['acc']==0
    assert relative_error(2,0) is None
    assert relative_error(-1,-2)==50


def test_illustrative_22_sample_example():
    # Structural illustration only: these are NOT coordinates from section 3.5.
    X=np.array([[0.]]*9+[[10.]]*10+[[.15],[30.],[40.]])
    result=GDPC(.1).fit(X).result_
    assert sorted(np.unique(result.labels[result.labels>=0],return_counts=True)[1])==[10,10]
    assert result.n_noise==2


def test_gdpc_transitivity_and_boundary():
    # Key 2 reaches the cluster through a member of group 1, not its center.
    model=GDPC(1)
    labels=model.fit_predict([[0.],[.9],[2.5],[2.6]])
    assert labels.tolist()==[0,0,0,0]
    labels=GDPC(1).fit_predict([[0.],[0.],[2.]])
    assert labels.tolist()==[0,0,-1]  # boundary comparison is strict


def test_optimized_distances_match_scalar_reference(monkeypatch):
    import math
    import src.gdpc as module
    rng=np.random.default_rng(42)
    inputs=[rng.random((60,3)),np.array([[0.],[.9],[2.5],[2.6],[8.]])]
    expected=[GDPC(.3).fit(X).result_ for X in inputs]
    def scalar_distances(A,B):
        return np.array([[math.dist(a,b) for b in B] for a in A])
    monkeypatch.setattr(module,'cdist',scalar_distances)
    for X,reference in zip(inputs,expected):
        result=GDPC(.3).fit(X).result_
        np.testing.assert_array_equal(result.labels,reference.labels)
        assert result.metadata==reference.metadata


@pytest.mark.parametrize('model',[lambda:GDPC(float('nan')),lambda:GDPC(.1,0),lambda:FCM(0),lambda:FCM(2,m=1),lambda:KMeansClusterer(0)])
def test_invalid_model_configuration(model):
    with pytest.raises(ValueError):model()


@pytest.mark.parametrize('truth,pred',[([],[]),([0],[0,1]),([float('nan')],[0]),([0],[-2]),([0],[.5])])
def test_invalid_metric_inputs(truth,pred):
    with pytest.raises(ValueError):evaluate_clustering(truth,pred)
