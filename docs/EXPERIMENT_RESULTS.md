# Experiment results

Updated 6 December 2026. Use the selected archives and manifests below as the source of numerical results; earlier summaries in this repository may describe superseded runs.

## Experiments

| Experiment | Selected evidence | Result and limits |
| --- | --- | --- |
| 01 — quality / Table 6 | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful main configurations, four Machine configurations blocked, and eight supplemental configurations. 36 prediction files and metrics were revalidated. Ecoli and Pendigits differ from the paper's stated data; Machine labels remain unverified. |
| 02 — runtime / Figure 9 | `results/runtime_runs.csv`, `results/manifests/20261130T162756826759.json` | 50 measurements: five repeats for each algorithm at 2k–10k Two Moons samples. GDPC's mean time is lower at all sizes, but it forms one cluster at 4k and 10k, where ARI/NMI are zero. Treat this as an archived speed/quality trade-off, not a general acceleration claim. |
| 03 — core-ratio ablation | `results/kaggle/downloads/03-v1/results/experiment/` | Ten successful single-seed configurations across Zoo and Two Moons. ARI plateaus from ratio 0.7 in these runs; this does not establish a global optimum. |
| 04 — Iris | `results/kaggle/downloads/04-v1/results/experiment/` | Four successful single-seed fits. GDPC forms four clusters and marks eight samples as noise; the three baselines receive the known class count. |

Experiment 01 has 28/32 completed main cells; the four blocked cells belong to Machine. The separate eight-cell supplement contains Segment-19 and Letter Recognition checks; it does not replace the paper's Segment-18 or Pendigits rows.

## Tracking and publication

The shared Forge project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Online runs [Experiment 01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3) and [Experiment 02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd) are readable through the authenticated API. The selected final 01 archive and 03/04 archives are offline W&B runs (`8xdyq1qu`, `5ub62p5j`, `zp51lbrv`). Direct anonymous project access returned HTTP 403, so public visibility is unverified.

The current 01/02 sources and session snapshots are on branch `feat/implement-phat-assigned-work`; their [01](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.py) and [02](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.py) Molab static previews load publicly with saved outputs. New Molab accounts are currently waitlisted, so hosted Run All must wait for account approval. See [remaining work](REMAINING_WORK.md) and [notebook notes](../notebooks/README.md).

## Reproduction notes

- DPC is implemented and no longer blocks Experiments 01/02 with `NotImplementedError`; the final 02 timing archive predates An's final DPC source update.
- GDPC's 4k/10k one-cluster outcomes remain in the results. No threshold was retuned against labels to change them.
- Experiments 03/04 use one seed each. Their differences are descriptive results for the selected configurations.
- See [Experiment 01](EXPERIMENT01.md), [Experiments 03/04](EXPERIMENT03_04.md), and the [method protocol](experimental_protocol.md) for detailed provenance and configuration.
