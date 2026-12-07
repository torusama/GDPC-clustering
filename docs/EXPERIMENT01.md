# Experiment 01 — Clustering quality and Table 6

The selected run is `20261204T085555358899`. It contains 28 successful main comparisons across the paper's eight-dataset matrix, four blocked Machine rows, and eight supplemental Segment-19/Letter comparisons. The main and supplemental branches are kept separate. Saved labels and metrics were revalidated; see [validation_handoff.json](../results/experiment01_review/task06-kaggle-20261204-final/validation_handoff.json).

## Evidence and links

- Selected archive: [results/experiment01_review/task06-kaggle-20261204-final](../results/experiment01_review/task06-kaggle-20261204-final/)
- Selected public W&B archive run: [sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c)
- [Experiment 01 Colab notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb)
- [Main records](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/main_results.csv) · [Supplemental records](../results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899/supplemental_results.csv)
- [Three-source comparison](../results/experiment01_review/task06-kaggle-20261204-final/author_comparison.csv) · [Dataset audit](../results/experiment01_review/task06-kaggle-20261204-final/dataset_audit.csv)
- [Selected run manifest](../results/experiment01_review/task06-kaggle-20261204-final/manifest.json) · [Author-code investigation](TASK06_INVESTIGATION.md)

The W&B run is a labeled archive-only publication of the selected evidence. It contains the main and supplemental result tables, figures, configuration, and provenance. No models were fit during publication. The older online run `0atxv3g3` remains historical; its row batch does not match the selected archive.

## Dataset identity and status

| Dataset | Observed or paper shape | Status and note |
| --- | --- | --- |
| Zoo | 101 × 16, 7 classes | Shape-matched; four successful methods |
| New Thyroid | 215 × 5, 3 classes | Shape-matched; four successful methods |
| Ecoli | 336 × 7, 8 classes | Source representation differs from the paper's eight features; four measurements are reported with this deviation |
| Machine | Paper reports 209 × 7 and 8 classes | Mapping from UCI fields to the paper's eight labels is unverified; all four main rows are blocked |
| Hayes–Roth | 132 × 4, 3 classes | Shape-matched; four successful methods |
| Sobar-72 | 72 × 19, 2 classes | Shape-matched; four successful methods |
| Segment | 2,310 × 18, 7 classes | Combined train/test data; constant feature excluded for the 18-feature branch |
| Pendigits | 10,992 × 16, 10 classes | UCI source differs from the paper's stated 20,000 samples and 26 classes |
| Segment-19 | 2,310 × 19, 7 classes | Supplemental sensitivity branch; retains the constant feature |
| Letter Recognition | 20,000 × 16, 26 classes | Separate hypothesis check; it is not Pendigits |

The word `verified` means that the source was checked; it does not establish that the authors used the same preprocessing. A matching shape is not proof of identical data. The repository preserves duplicates, source order, identifiers, target separation, partition choices, source-file hashes, and dataset fingerprints in the manifests.

## Results and interpretation

The GDPC scores for the principal data deviations include:

| Dataset | ARI, team / paper | NMI, team / paper | Homogeneity, team / paper |
| --- | ---: | ---: | ---: |
| Ecoli, 7 features | 0.582 / 0.632 | 0.548 / 0.606 | 0.534 / 0.539 |
| Segment, 18 features | 0.420 / 0.430 | 0.617 / 0.580 | 0.792 / 0.757 |
| Pendigits, UCI source | 0.425 / 0.504 | 0.666 / 0.602 | 0.719 / 0.695 |

Paper values are shown as references, not substituted for team measurements. The Letter comparison against the paper's Pendigits row is only a separate hypothesis check. It does not establish that the paper mislabeled Pendigits. The report preserves missing and ambiguous reference values as unavailable rather than guessing them.

GDPC returns noise on several datasets; noise is retained in external metrics and counted as incorrect in Hungarian-matched ACC. Read cluster/noise counts alongside the quality scores. A high homogeneity score can coexist with over-segmentation.

## Author-code comparison and limits

The original author functions were pinned and called through an I/O adapter; the clustering algorithm was not modified. Seven author-code comparisons completed. Pendigits and Letter timed out within the allocated Kaggle budgets; this does not show that a longer run would fail. Machine remains blocked because its paper label mapping has not been verified. The three evidence sources—paper, author code, and team implementation—are linked only where dataset identity and fingerprints support the comparison.

The local implementation uses deterministic, documented interpretations where the paper is underspecified. These results support a partial reproduction, not an exact recovery of every author condition. See the [full experiment results](EXPERIMENT_RESULTS.md), [Machine reconstruction](MACHINE_RECONSTRUCTION.md), and [Task 06 investigation](TASK06_INVESTIGATION.md).
