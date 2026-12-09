# Experiment 01 — Clustering quality

The selected run, `20261204T085555358899`, contains 28 successful main comparisons, four blocked Machine records, and eight separate Segment-19/Letter comparisons. The selected archive's saved labels and metrics were revalidated.

## Evidence

- [Selected archive](../results/experiment01_review/task06-kaggle-20261204-final/)
- [Validation summary](../results/experiment01_review/task06-kaggle-20261204-final/validation_handoff.json)
- [Public W&B run sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c)
- [Colab notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb)

## Dataset identity

| Dataset | Observed shape | Status |
| --- | --- | --- |
| Zoo | 101 × 16, 7 classes | Matches reported shape |
| New Thyroid | 215 × 5, 3 classes | Matches reported shape |
| Ecoli | 336 × 7, 8 classes | Source has seven features; paper reports eight |
| Machine | 209 × 8 observed | Paper's eight-class label mapping is unknown; main rows are blocked |
| Hayes–Roth | 132 × 4, 3 classes | Matches reported shape |
| Sobar-72 | 72 × 19, 2 classes | Matches reported shape |
| Segment | 2,310 × 18, 7 classes | Combined partitions; constant feature removed |
| Pendigits | 10,992 × 16, 10 classes | UCI source differs from the paper's 20,000 samples and 26 classes |
| Segment-19 | 2,310 × 19, 7 classes | Supplemental sensitivity branch |
| Letter | 20,000 × 16, 26 classes | Separate hypothesis; it does not replace Pendigits |

A matching shape does not prove identical preprocessing. Source files, partitions, sample order, and fingerprints are recorded in the archive.

## Selected GDPC comparisons

| Dataset | ARI, team / paper | NMI, team / paper | Homogeneity, team / paper |
| --- | ---: | ---: | ---: |
| Ecoli, 7 features | 0.582 / 0.632 | 0.548 / 0.606 | 0.534 / 0.539 |
| Segment, 18 features | 0.420 / 0.430 | 0.617 / 0.580 | 0.792 / 0.757 |
| Pendigits, UCI source | 0.425 / 0.504 | 0.666 / 0.602 | 0.719 / 0.695 |

These comparisons retain the documented data differences; they do not identify which implementation choice caused each gap. Letter is a separate hypothesis check, not evidence that the paper used a different dataset. Missing or ambiguous paper values remain unavailable.

Seven author-code dataset comparisons completed. Pendigits and Letter reached their recorded runtime budgets; this does not show that longer runs would fail. Machine remains blocked until its paper labels or construction rule are verified. The [Machine label analysis](MACHINE_RECONSTRUCTION.md) keeps the UCI PRP hypothesis separate from the main matrix.
