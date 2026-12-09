# Experimental protocol

This protocol separates team choices from settings confirmed by the paper. Complete per-run configurations are preserved in the result manifests.

## Data and metrics

Loaders preserve sample order and duplicates, separate targets from features, and record source hashes and dataset fingerprints. Features are min–max scaled; this is a shared team choice where the paper's preprocessing is not fully specified. All methods in a comparison receive the same feature matrix. Reference labels are used only for evaluation; GDPC does not receive labels or a requested cluster count.

ACC uses one-to-one Hungarian matching, counts noise points as incorrect, and includes all samples. ARI, NMI, and homogeneity also include every sample and treat `-1` as a predicted group. NMI uses arithmetic averaging. Relative error is not reported for a zero paper reference; absolute error is retained.

The paper's Machine labels remain unavailable, so that comparison is blocked. Ecoli and Pendigits use source shapes that differ from the paper. Segment-19 and Letter are supplemental analyses; Letter does not replace Pendigits. See the [Experiment 01 audit](EXPERIMENT01.md) and [Machine label analysis](MACHINE_RECONSTRUCTION.md).

## Algorithm choices

GDPC uses Euclidean distance and strict `d < dc` neighbourhood membership. The core threshold is selected from positive group densities at index `ceil(core_ratio × n) - 1`. Core expansion assigns a group when its key is within `2dc` of a core sample, then restarts. Input order resolves ties; remaining boundary groups are assigned deterministically and singletons become noise. These rules are documented interpretations of the paper.

DPC counts other samples within `d < dc`, orders samples by density and input index, selects the root first, then ranks additional centres by `rho × delta`. Labels propagate through parent links. DPC receives `k`; this baseline policy is a team choice, not a claim about the authors' exact implementation.

## Experiment settings

| Experiment | Fixed settings |
| --- | --- |
| 01 — Quality | Seed 42; registered GDPC `dc`; `core_ratio=0.7`; DPC uses the same `dc`; K-Means and FCM receive the known class count. |
| 02 — Runtime | Two Moons, noise 0.05, seed 42, shuffled input, `dc=0.1`, `core_ratio=0.7`, and DPC `k=2`; one warm-up and five timed repeats per size. |
| 03 — Ablation | Seed 42; `core_ratio` in 0.3, 0.5, 0.7, 0.9, and 1.0 on Zoo and 2,000-sample Two Moons; one fit per configuration. |
| 04 — Iris | Min–max features; `dc` set to the second percentile of positive pairwise distances before evaluation; baselines receive `k=3`. |

The Experiment 02 timer covers estimator fitting, including distance calculations and centre selection. It excludes data generation/loading, preprocessing, metrics, plotting, and tracking. Measurements describe their recorded host and are not hardware-independent speed claims.
