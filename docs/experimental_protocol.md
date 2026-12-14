# Experimental protocol

The settings below are team choices where the paper leaves details unspecified. Full measured configurations and environments remain in each run manifest.

## Data and evaluation

Loaders preserve sample order and duplicates, separate targets from features, and record source hashes and input fingerprints. Features use min–max scaling, with constant columns mapped to zero. All methods in a comparison receive the same matrix. GDPC receives neither labels nor a requested cluster count; baselines receive the known class count where needed.

ACC uses one-to-one Hungarian matching, includes every sample and counts noise as incorrect. ARI, arithmetic-average NMI and homogeneity include all samples, with `-1` treated as a predicted group. Zero paper references have no relative-error percentage. Missing or ambiguous references remain unavailable.

## Algorithms

GDPC uses Euclidean distance, strict `d < dc` grouping, and a core threshold at index `ceil(r × m) - 1` of the descending positive group densities. Core expansion checks keys against assigned core samples within `2dc` and restarts after each assignment. Input order resolves ties. The current expansion loop has a cubic worst-case distance path; rowwise storage does not reduce that work bound.

DPC counts other samples within `d < dc`, orders by density and input index, selects the root first, then ranks remaining centres by `rho × delta`. Labels propagate through parent links. These deterministic policies are documented baseline choices.

## Experiment settings

| Experiment | Declared protocol |
| --- | --- |
| 01 | Seed 42, registered GDPC `dc`, core ratio 0.7; DPC uses the same cutoff. K-Means uses k-means++, 10 initializations, 300 iterations and tolerance 1e-4. FCM uses m=2, 300 iterations and tolerance 1e-5. |
| 02 | Two Moons at 2,000–10,000 samples, noise 0.05, seed 42, shuffled input, min–max scaling, dc=0.1, core ratio 0.7, DPC k=2; one warm-up and five paired repeats per size. |
| 03 | Zoo and 2,000-sample Two Moons; fixed inputs, order and seed 42; ratios 0.3/0.5/0.7/0.9/1.0 with 0.7 as reference; Zoo dc=0.718 and Two Moons dc=0.1. |
| 04 | Iris, all four scaled features; dc is the second percentile of positive pairwise distances, chosen without labels; core ratio 0.7; baselines receive k=3. PCA is for display only. |

Timing covers estimator fitting, including distances and centre selection, and excludes preprocessing, evaluation, plots and tracking. Experiments 03/04 use single-thread, single-seed fits; they do not estimate between-seed variability or support general speed rankings. Experiment 02 describes its recorded Colab host, not hardware-independent performance.

The [results](EXPERIMENT_RESULTS.md) preserve dataset deviations, excluded Machine entries and author-code timeouts.
