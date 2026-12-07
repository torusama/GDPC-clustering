# DPC Baseline

The project includes an independent Density Peak Clustering implementation at `src/dpc.py`. It is used as a comparison method in Experiments 01, 02, and 04. The earlier `NotImplementedError` placeholder was resolved; DPC no longer blocks the comparison workflows. See the historical [implementation baseline](BASELINE.md) for context.

## Method used in this repository

For a feature matrix `X`, `dc` is supplied explicitly. The local cutoff density of point `i` is the number of *other* samples at Euclidean distance strictly less than `dc`; distinct duplicate samples count as neighbours. Samples are processed in descending density order. Input index breaks ties, making the total order deterministic.

For each non-root sample, `delta` is its distance to the nearest sample earlier in that total order. The root is the first sample and receives the maximum distance to any sample. The requested centre count `k` is known in advance. The root is always retained as the first centre; the remaining centres are ranked by descending `gamma = rho * delta`, then density, then input index. Labels propagate through parent links in density order.

This is an automatic policy for a controlled baseline. Equal-density points may be predecessors under the documented total order, and the root is forced as a centre. The implementation assigns every sample; it does not apply DPC halo detection or emit `-1` noise labels. These choices are explicit comparison rules, not claims that the original GDPC authors used the same baseline policy.

## Distance and resource modes

The `full` mode constructs and reuses the pairwise distance matrix. For `n` samples and `d` features, it uses `O(n²)` distance memory and `O(n²d)` distance work. The `rowwise` mode computes exact distances in bounded rows, using `O(n)` distance workspace and `O(nd)` reordered feature storage. It preserves `O(n²d)` time; reduced storage does not make the method linear-time. No `n × n × d` tensor is created.

Both modes share the same ordering and tie rules. The rowwise mode is used for larger datasets to avoid persistent quadratic storage. Runtime measurements cover estimator fitting only and must be interpreted with the host and environment recorded in each archive.

## API and validation

`fit(X)` returns the fitted model and exposes a `ClusteringResult` with integer labels, selected centres, and diagnostics including density, delta, gamma, parents, density order, requested `k`, and distance mode. `fit_predict(X)` returns a copy of the labels. The implementation does not mutate the caller's input or store the full distance matrix in result metadata.

Inputs must be a non-empty finite numeric matrix with at least one feature and `n >= k`. Single samples, constant columns, duplicate points, and an all-zero density vector are valid. Distance overflow raises `ValueError`. A failed fit clears stale results so a previous fit cannot be mistaken for a new one.

The decision-graph helper plots `rho` against `delta` from an existing fitted result; it does not fit DPC again. It supports a file output and headless Matplotlib backends. Point labels are limited to at most 100 samples to avoid unreadable overlap.

## Experiment settings

- **Experiment 01:** use the registered GDPC `dc` for each dataset, so DPC and GDPC receive the same cutoff under the team protocol. Baselines receive the known class count; GDPC receives no requested `k`.
- **Experiment 02:** Two Moons, seed 42, noise 0.05, shuffled order, min–max scaling, `dc=0.1`, and `k=2`; one warm-up and five timed repeats per size.
- **Experiment 04:** Iris, min–max scaling, `dc` fixed to the second percentile of positive pairwise distances, and `k=3`. PCA is used only after fitting for visualization.

These settings and the metric definitions are listed in the [experimental protocol](experimental_protocol.md). The corresponding measurements are in the [experiment index](experiments.md) and [results report](EXPERIMENT_RESULTS.md).
