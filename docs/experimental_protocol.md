# Experimental Protocol

This document records the team's implementation choices. They should not be read as details confirmed by the original authors unless explicitly stated.

## Data and evaluation

The loader preserves sample order and identifiers; target labels are not included in `X`. Column-wise min–max scaling and mapping constant columns to zero are team choices. All methods in a comparison receive the same feature matrix. Blocked datasets require an explicit exploratory path and must not be presented as exact reproductions. Machine is not converted from regression to classes, and Letter does not replace Pendigits.

The main Experiment 01 archive uses source-verified Ecoli and Pendigits with their documented differences from paper-reported shapes. Segment combines its train and test partitions and removes the verified constant column. `segment19` and Letter are supplemental. Machine remains blocked because the paper's eight-class labels are unavailable. A separate reconstruction uses the eight PRP ranges listed in UCI's `machine.names`; those inferred labels have not been confirmed as the paper's labels. See [Machine reconstruction](MACHINE_RECONSTRUCTION.md) and the [dataset investigation](TASK06_INVESTIGATION.md).

ACC uses one-to-one Hungarian matching on non-noise clusters, counts every noise point as incorrect, and uses all samples as the denominator. ARI, NMI, and homogeneity use every sample and treat `-1` as a predicted cluster. NMI uses arithmetic averaging. If the paper value is zero, relative error is undefined; report absolute error only.

## GDPC implementation

Input order determines the first eligible group and resolves ties. Neighbourhood membership uses distance `< dc`; density is the number of other samples in that neighbourhood. The density threshold is taken from the positive density values in descending order at index `ceil(core_ratio * n) - 1`; the default ratio is 0.7. Core expansion follows Algorithm 2 with distance from a key to any core sample `<= 2dc`, restarting after every addition. Boundary points are not expanded as cores; remaining positive-density boundary groups are assigned to their nearest centre, and remaining singletons are noise. If there is no core group, all samples are noise. These tie and boundary rules are the team's interpretation.

## DPC baseline

DPC density counts other samples within `< dc`. Samples are ordered by descending density, with input index breaking ties. Delta is distance to the nearest sample earlier in that total order; the root receives the maximum pairwise distance. Centres are ranked with the root first and then by descending `rho * delta`, followed by density and input index. Labels propagate through parent links in density order. This deterministic automatic-centre policy is a team baseline and is not claimed to match a particular author implementation. Rowwise distance storage uses O(n) auxiliary memory and O(n²) time.

## Parameters and timing

Experiment 01 uses each dataset's registered GDPC `dc` and `core_ratio=0.7`. DPC uses the same `dc` as the team comparison condition. Baselines receive the known class count; GDPC does not receive `y` or a requested cluster count. K-Means uses k-means++, `n_init=10`, `max_iter=300`, `tol=1e-4`, and Lloyd's algorithm. FCM uses `m=2`, `max_iter=300`, and `tol=1e-5`. The random seed is 42.

Experiment 02 uses shuffled Two Moons data with `noise=0.05`, seed 42, min–max scaling, `dc=0.1`, and `core_ratio=0.7`; DPC is asked for two centres. These are team choices because Figure 9 does not give the complete parameter set. For each size, all repeats use the same data. Each method gets one warm-up and five timed repeats, with method order rotated. The summary reports the mean and sample standard deviation (`ddof=1`) without the warm-up. The timer covers `fit_predict`, including distances and automatic centre selection, but excludes loading, scaling, metrics, plots, and tracking. Cluster and noise counts plus ACC/ARI/NMI are recorded to expose degenerate partitions.

## Evidence and publication

CSV files hold measured rows; manifests record parameters, environment, dataset fingerprints, source revision, and hashes. Blocked and failed rows do not receive invented runtimes. Figure 9 is compared qualitatively because its bar heights are not precise numeric observations. The W&B project is public and the selected 01–04 archives are published as archive-only runs; publication did not refit models. Colab notebooks display saved evidence by default and require explicit opt-in plus a new output directory for fresh fits.
