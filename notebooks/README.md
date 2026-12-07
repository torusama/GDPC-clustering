# Experiment notebooks

All four experiments are available as native Google Colab notebooks. Each notebook reads its selected archive by default, validates its manifest and expected outputs, and displays the recorded metrics, figures, and provenance without fitting a model or requiring W&B credentials.

| Notebook | Colab | Scope | Selected W&B archive run |
| --- | --- | --- | --- |
| 01 — Clustering quality | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | Table 6 comparison; 28 successful main records, four blocked Machine records, eight supplemental records | [sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 — Runtime comparison | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | Five repeats per method at five Two Moons sizes; GDPC forms one cluster at 4,000 and 10,000 samples | [1m49rggo](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 — Core-ratio ablation | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/03_ablation_study.ipynb) | Ten validated single-seed configurations across Zoo and Two Moons | [na699jsw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 — New dataset | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/04_new_dataset.ipynb) | Four validated single-seed fits on Iris | [yyqpuggw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

The selected W&B runs are archive-only publications of the recorded result files; no models were refit to create them. The shared project is [datamining-gdpc/gdpc-reproduction](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Anonymous project and run listing was verified.

To inspect a different saved archive, set `GDPC_REUSE_ARCHIVE`. A new fit requires `GDPC_RUN_PENDING=1` and a new `GDPC_RESULTS_DIR`; existing archives are never overwritten. See the [experiment protocol](../docs/experimental_protocol.md), [detailed results](../docs/EXPERIMENT_RESULTS.md), and [setup guide](../docs/getting-started.md).
