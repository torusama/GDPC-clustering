# Task 06: Dataset and Author-Code Investigation

This note records the source audit behind Experiment 01. The selected values and final reproduction limits are summarized in [Experiment 01](EXPERIMENT01.md), [data sources](../data/README.md), and [remaining work](REMAINING_WORK.md).

## Dataset identity and preprocessing

- **Ecoli:** UCI contains 336 rows, seven numeric features, an identifier, and eight classes. The identifier and target are excluded from `X`; the paper reports eight dimensions. The cause of this mismatch is unknown, so the comparison is marked as reproduction with deviation.
- **Segment:** UCI provides 210 training and 2,100 test rows with 19 columns. The partitions are concatenated in their source order. The constant `region-pixel-count` column is excluded in the 18-feature main branch and retained in a separate Segment-19 sensitivity branch.
- **Pendigits:** the UCI train/test partitions contain 10,992 rows, 16 features, and 10 classes. The paper reports 20,000 rows and 26 clusters; no source evidence confirms the discrepancy. Pendigits remains the main dataset name and is not replaced.
- **Letter Recognition:** UCI contains 20,000 × 16 rows with 26 letters. It is an independent supplemental hypothesis branch, not a substitute for Pendigits.
- **Machine:** UCI Computer Hardware is a regression source. Eight PRP ranges listed in `machine.names` define a separate hypothesis branch, but the paper does not confirm that label rule. Machine remains blocked in the main Table 6 matrix. See [Machine reconstruction](MACHINE_RECONSTRUCTION.md).

All four methods in a comparison receive the same ordered feature matrix. Ground-truth labels are used for evaluation only. Source files, partitions, columns, SHA-256 values, and data fingerprints are recorded in the archives. Min–max scaling is a team choice where the authors' complete preprocessing is unavailable.

## Author-code comparison

The authors' public repository was pinned to commit `28b118fdb85e9f72782cf83669fba4602bfd5020`. The original GDPC function was imported in an isolated environment with `perpy` 0.1.14. The adapter supplied verified feature matrices in place of interactive file input; it did not modify the algorithm or execute the hard-coded main script. This is an original function with an I/O adapter, not an unmodified end-to-end author workflow.

The original density threshold and grouping are comparable, but observable differences remain in sort stability, core-expansion restart behavior, boundary checks, fallback assignment, and noise labels. These observations do not isolate their effect on metric differences. Positive noise sentinels in original outputs are preserved; converting them to `-1` is only a separate evaluation sensitivity check.

Initial 90-second subprocess limits were insufficient for several datasets. Later Kaggle runs used longer budgets; author-code Pendigits and Letter still reached their recorded limits. A timeout is not evidence that a longer run must fail. Selected team results are retained separately and are not replaced with author-code timeout values. See [historical Kaggle provenance](KAGGLE_RUNS.md).

## Current publication

The selected Experiment 01 evidence is listed in the [experiment index](experiments.md). The current branch publishes four archive-first Colab notebooks and the selected 01–04 W&B archive runs. Machine remains blocked in the main paper comparison, while its inferred PRP branch remains supplemental.
