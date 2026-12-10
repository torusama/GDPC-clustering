"""Minimal counterexamples for observed behavior of the pinned author's source.

These tests execute its original function AST, not a rewritten team algorithm.
Only the perpy Euclidean distance dependency is supplied as a small test stub.
"""
import ast
from pathlib import Path
from types import SimpleNamespace

import numpy as np


def original_clustering():
    root = Path(__file__).resolve().parents[1]
    source = root / 'results/machine_reconstruction/prp-uci-ranges-20261204/GDPC_release.py'
    tree = ast.parse(source.read_text(encoding='utf-8'))
    functions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)], type_ignores=[])
    namespace = {'np': np, 'py': SimpleNamespace(dist=lambda a, b: np.sqrt(np.sum((a-b)**2)))}
    exec(compile(functions, str(source), 'exec'), namespace)
    return namespace['clustering']


def test_author_fallback_assigns_only_boundary_key_and_leaves_positive_sentinel():
    X = np.array([[0.], [.01], [10.], [10.01]])
    labels, centers = original_clustering()(X, [[0, 1], [2, 3]], [0], [1], .1)
    assert centers == [0]
    assert labels == [0, 0, 0, 1]
    assert labels[2] != labels[3]  # The two members of one boundary group split.
    assert labels[3] == len(centers)  # A positive sentinel, not -1 noise.


def test_author_fallback_uses_sample_label_index_instead_of_center_label():
    X = np.array([[10.], [10.01], [0.], [.01], [-10.], [-10.01]])
    labels, centers = original_clustering()(X, [[0, 1], [2, 3], [4, 5]], [1, 0], [2], .1)
    assert centers == [2, 0]
    assert np.argmin(np.abs(X[centers, 0] - X[4, 0])) == 0
    assert labels[centers[0]] == 0
    assert labels[4] == labels[0] == 1  # r[nest_c] reads sample 0 instead.
