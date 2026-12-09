# Group Density Peak Clustering

This course project implements and evaluates [Group Density Peak Clustering (GDPC)](https://doi.org/10.1155/2022/4176101) against DPC, K-Means, and Fuzzy C-Means. The repository includes the source code, reproducible Colab notebooks, selected experiment evidence, the original paper, and the English report.

## Team

| Member | Student ID | Responsibilities |
| --- | --- | --- |
| Võ Tấn An | 24127318 | Project integration, DPC, Experiments 03–04 |
| Trịnh Tấn Phát | 24127485 | Data pipeline, GDPC and baselines, evaluation, Experiments 01–02, report |

## Experiments

| Experiment | Colab notebook | Selected W&B run |
| --- | --- | --- |
| 01 — Clustering quality | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | [sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 — Runtime comparison | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | [1m49rggo](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 — Core-ratio ablation | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/03_ablation_study.ipynb) | [na699jsw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 — Iris evaluation | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/04_new_dataset.ipynb) | [yyqpuggw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

The shared [W&B project](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction) contains archive-only publications of the selected results. By default, notebooks display saved evidence without fitting models or requiring W&B credentials. See the [notebook index](notebooks/README.md) for details.

## Setup and project files

- Local setup: [getting started](docs/getting-started.md)
- Dataset sources and checksums: [data/README.md](data/README.md)
- Experimental methods, selected results, and limitations: [docs/README.md](docs/README.md)
- Original paper: [paper/paper.pdf](paper/paper.pdf)
- English report: [Report.pdf](Report.pdf)

The repository and report are maintained in English. Google Colab is the supported notebook platform for this project.
