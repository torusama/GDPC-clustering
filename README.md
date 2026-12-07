# Group Density Peak Clustering

Course project implementing and evaluating [Group Density Peak Clustering (GDPC)](https://doi.org/10.1155/2022/4176101) against Density Peak Clustering (DPC), K-Means, and Fuzzy C-Means. The repository contains the source code, selected experiment evidence, Colab notebooks, the original paper, and the English report.

## Team

| Member | Student ID | Main responsibilities |
| --- | --- | --- |
| Võ Tấn An | 24127318 | Project base and integration, DPC, Experiments 03–04 |
| Trịnh Tấn Phát | 24127485 | Data pipeline, GDPC and comparison methods, evaluation, Experiments 01–02, report |

## Experiments

| Experiment | Google Colab notebook | Selected W&B evidence |
| --- | --- | --- |
| 01 — Clustering quality (Table 6) | [Open notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | [Selected archive run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 — Runtime comparison (Figure 9) | [Open notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | [Selected archive run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 — Core-ratio ablation | [Open notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/03_ablation_study.ipynb) | [Selected archive run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 — Evaluation on Iris | [Open notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/04_new_dataset.ipynb) | [Selected archive run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

The shared [Weights & Biases project](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction) contains the selected tables, figures, configurations, and provenance. The selected archive runs publish saved measurements only; they do not rerun model fitting.

## Setup and evidence

For local installation and run instructions, see the [getting-started guide](docs/getting-started.md). The notebooks read validated result archives by default and do not require W&B credentials. Fresh fits require explicit opt-in and a new output directory.

- Original paper: [paper/paper.pdf](paper/paper.pdf)
- Report: [Report.pdf](Report.pdf) (preserved working copy; review the final Overleaf export before submission)
- Dataset sources, versions, and checksums: [data/README.md](data/README.md)
- Experiment protocols, results, and limitations: [docs/README.md](docs/README.md)

**Platform and language:** the teaching assistant approved Google Colab instead of Molab because the group's new Molab account was waitlisted. The assignment allows Vietnamese or English; the submitted report and maintained, submission-facing project materials use English. Historical Marimo sources remain for Kaggle run provenance.
