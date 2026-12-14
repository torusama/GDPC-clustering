# Group Density Peak Clustering

Independent implementation and evaluation of [GDPC (Wang et al., 2022)](https://doi.org/10.1155/2022/4176101) against DPC, K-Means and Fuzzy C-Means. The English report presents a partial reproduction with dataset deviations and unavailable reference results stated explicitly.

## Team

| Member | Student ID | Responsibilities |
| --- | --- | --- |
| Võ Tấn An | 24127318 | Project base, DPC, Experiments 01/03/04, final integration |
| Trịnh Tấn Phát | 24127485 | Data pipeline, GDPC, baselines/evaluation, Experiment 02, report |

## Experiments

| Experiment | Purpose | Open in Colab | Selected measurements |
| --- | --- | --- | --- |
| [01 · Clustering quality](notebooks/01_clustering_performance.ipynb) | Compare with Table 6 | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/01_clustering_performance.ipynb) | 28 eligible main cases and 8 separate supplemental cases. Historical quality archive |
| [02 · Runtime comparison](notebooks/02_runtime_comparison.ipynb) | Compare GDPC and DPC on Two Moons | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/02_runtime_comparison.ipynb) | 50 Colab measurements, 6 December 2026 |
| [03 · Core-ratio ablation](notebooks/03_ablation_study.ipynb) | Test five core ratios, with 70% as reference | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/03_ablation_study.ipynb) | 10 configurations on Colab, 10 December 2026 |
| [04 · Iris evaluation](notebooks/04_new_dataset.ipynb) | Compare four methods on 150 × 4 features | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/04_new_dataset.ipynb) | 4 fits on Colab, 10 December 2026 |


Open a notebook in Colab, keep `RUN_MODE = "archive"` and `TRACKING_MODE = "disabled"`, then select **Run all**. Setup installs dependencies; review displays saved evidence without fitting models or requiring W&B credentials. The [notebook guide](notebooks/README.md) explains fresh measurements and tracking.

| Experiment | W&B evidence |
| --- | --- |
| 01 | [Historical quality publication](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 | [Saved Colab timing archive](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 | [Completed ablation run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/ysv6ckc4) |
| 04 | [Completed Iris run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/fhwu0vjq) |


Anonymous access to the W&B project and all four selected runs was verified on 14 December 2026, including configurations, metrics and downloadable evidence. Checked-in inputs, predictions and manifests also support independent review without credentials.

## Setup and materials

- [Local setup and notebook modes](docs/getting-started.md)
- [Selected results and limitations](docs/EXPERIMENT_RESULTS.md)
- [Dataset sources and fingerprints](data/README.md)
- [Documentation](docs/README.md)
- [Original paper](paper/paper.pdf) and [report](Report.pdf)
- [Report source and build](report/README.md)

The main evaluation covers 28 eligible cases on seven datasets. Machine is excluded because its eight-class target mapping is unknown; Ecoli/Pendigits differ from the paper's source shapes. The two supplemental studies use one seed. See the results guide for complete limitations. Google Colab is used under the teaching assistant's approved substitution for Molab.
