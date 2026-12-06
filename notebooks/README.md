# Notebooks

The four marimo notebooks provide the experiment workflow and saved-result views.

| Notebook | Scope | Selected local evidence |
| --- | --- | --- |
| [01 — Clustering performance](01_clustering_performance.py) | Table 6 quality comparison | 28 main successes, four Machine blocked, eight supplemental records. |
| [02 — Runtime comparison](02_runtime_comparison.py) | Figure 9 runtime comparison | 50 measurements across five Two Moons sizes. |
| [03 — Core-ratio ablation](03_ablation_study.py) | Zoo and Two Moons | Ten single-seed configurations. |
| [04 — Iris](04_new_dataset.py) | Four-method new-data comparison | Four single-seed fits. |

Notebooks 01/02 read their selected saved archives by default; they do not refit unless `GDPC_RUN_EXPERIMENT=1`. See [the run protocol](../docs/experimental_protocol.md) and [current results](../docs/EXPERIMENT_RESULTS.md).

The locally edited 01/02 files and session snapshots have not yet been published to a current GitHub branch. Their updated hosted Molab preview and Run All remain to be verified. Do not change 03/04 publication links/status in that update.
