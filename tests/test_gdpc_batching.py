"""Policy checks for exact row-wise GDPC distance batching."""

import numpy as np

from src.gdpc import GDPC


# preserve the first cluster when a boundary group can reach two distinct cores.
def test_boundary_first_eligible_cluster():
    features=np.array([[-1.0],[-1.0],[1.0],[1.0],[0.0]])
    model=GDPC(0.6).fit(features)
    assert model.result_.labels.tolist()==[0,0,1,1,0]
    assert model.result_.metadata['center_indices']==[0,2]


# preserve inclusive core merging and strict boundary assignment at exactly 2dc.
def test_core_and_boundary_cutoffs():
    assert GDPC(0.5).fit_predict([[0.0],[0.0],[1.0],[1.0]]).tolist()==[0,0,0,0]
    assert GDPC(0.5).fit_predict([[0.0],[0.0],[1.0]]).tolist()==[0,0,-1]


# prevent accidental quadratic distance allocations while batching candidate samples.
def test_gdpc_distance_workspace(monkeypatch):
    import src.gdpc as module
    original=module.cdist
    shapes=[]

    # record operand shapes without changing distance calculations.
    def checked_distance(first,second):
        shapes.append((first.shape,second.shape))
        return original(first,second)

    monkeypatch.setattr(module,'cdist',checked_distance)
    GDPC(0.2).fit(np.random.default_rng(42).random((80,3)))
    assert shapes
    assert all(first[0]==1 for first,second in shapes)
