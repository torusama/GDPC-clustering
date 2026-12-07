# Experiment index

The selected archives, not earlier notebook or W&B runs, are the source of report values. Each linked W&B run is a labeled archive-only publication with saved tables, figures, configuration, and provenance. No fitting was performed to publish these archives.

| Experiment | Colab notebook | Selected archive | W&B run |
| --- | --- | --- | --- |
| 01 — Clustering quality / Table 6 | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | `results/experiment01_review/task06-kaggle-20261204-final/` | [sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 — Runtime / Figure 9 | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | `results/experiment02_colab/20261206T075218409055/` | [1m49rggo](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 — Core-ratio ablation | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/03_ablation_study.ipynb) | `results/kaggle/downloads/03-v1/results/experiment/` | [na699jsw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 — Iris | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/04_new_dataset.ipynb) | `results/kaggle/downloads/04-v1/results/experiment/` | [yyqpuggw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

The shared W&B destination is [datamining-gdpc/gdpc-reproduction](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction) on Forge. Anonymous GraphQL access listed the project and selected runs.

Historical online runs `0atxv3g3` and `sal4eejd` remain in the project. They do not represent the final selected 01/02 archives: the older 01 run has a different success/blocked split, and the older 02 run has different timing values. The additional Colab-executed 03/04 runs also remain available; their fit times are from a different execution than the selected Kaggle archives. Use the selected archive runs above when tracing report numbers.

See the [notebook index](../notebooks/README.md), [detailed results](EXPERIMENT_RESULTS.md), [run protocol](experimental_protocol.md), and [handoff](HANDOFF.md).
