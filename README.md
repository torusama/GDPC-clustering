<div align="center">

# GDPC

### Group Density Peak Clustering · Reproduction & Evaluation

Compare four clustering methods and trace every reported result to its measured evidence.

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](docs/getting-started.md)
[![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)](src/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)](requirements-colab.txt)
[![Google Colab](https://img.shields.io/badge/Google%20Colab-F9AB00?logo=googlecolab&logoColor=white)](notebooks/README.md)
[![W&B](https://img.shields.io/badge/Weights%20%26%20Biases-FFBE00?logo=weightsandbiases&logoColor=black)](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction)

**Data Mining · HCMUS · Project 03**

[Report](Report.pdf) · [Original paper](paper/paper.pdf) · [Notebooks](notebooks/README.md) · [Documentation](docs/README.md)

</div>

---

## Overview

This project reproduces [Group Density Peak Clustering (Wang et al., 2022)](https://doi.org/10.1155/2022/4176101) and compares it with DPC, K-Means, and Fuzzy C-Means. Four notebooks cover clustering quality, repeated runtime measurements, a core-ratio ablation, and evaluation on Iris.

The repository includes the implementation, exact evaluation inputs, saved predictions, experiment manifests, and an editable IEEE report. The report describes a **partial paper reproduction**, with dataset mismatches and unavailable reference results stated explicitly.

## Features

- Compare ACC, ARI, NMI, and Homogeneity alongside cluster and noise counts.
- Inspect 50 saved Colab timing measurements with repeated fits and warm-up handling.
- Evaluate five core ratios on Zoo and Two Moons, then compare four methods on Iris.
- Run all four notebooks in archive mode without credentials, external dataset downloads, or model fitting.
- Measure new results on Colab and optionally upload metrics, plots, labels, inputs, source, and analysis to your own W&B project.
- Recompute report metrics from saved predictions and exact inputs before generating tables.

## Quick start

**Review the submission:** open a notebook below in Colab, choose a CPU runtime, and select **Runtime → Run all**. Keep `RUN_MODE = "archive"` and `TRACKING_MODE = "disabled"` in the first code cell. Setup clones this repository and installs dependencies. W&B login is unnecessary.

| Experiment | Purpose | Open in Colab | Selected measurements |
| --- | --- | --- | --- |
| [01 · Clustering quality](notebooks/01_clustering_performance.ipynb) | Compare with Table 6 | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/01_clustering_performance.ipynb) | 28 eligible main cases and 8 separate supplemental cases. Historical quality archive |
| [02 · Runtime comparison](notebooks/02_runtime_comparison.ipynb) | Compare GDPC and DPC on Two Moons | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/02_runtime_comparison.ipynb) | 50 Colab measurements, 6 December 2026 |
| [03 · Core-ratio ablation](notebooks/03_ablation_study.ipynb) | Test five core ratios, with 70% as reference | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/03_ablation_study.ipynb) | 10 configurations on Colab, 10 December 2026 |
| [04 · Iris evaluation](notebooks/04_new_dataset.ipynb) | Compare four methods on 150 × 4 features | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/04_new_dataset.ipynb) | 4 fits on Colab, 10 December 2026 |

Archive mode displays historical runtimes and performs the notebook's validation. It creates **no new measurements**. Notebooks 03/04 make scratch copies before regenerating plots. Original executed Colab notebooks remain in [submitted notebooks](results/colab/submitted_notebooks/20261210/).

**Measure again:** switch `RUN_MODE` to `"run"` and use a Google Colab kernel. Keep tracking `"disabled"` to save locally in the runtime, or choose `"online"` for W&B. Each execution creates a new result directory. Experiment 01 includes large inputs and can take substantially longer than Iris. Download results before the runtime expires.

See [notebook instructions](notebooks/README.md) for online tracking, VS Code setup, and retrying an upload without fitting again.

## Experiment tracking

| Experiment | W&B evidence |
| --- | --- |
| 01 | [Historical quality publication](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 | [Saved Colab timing archive](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 | [Completed ablation run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/ysv6ckc4) |
| 04 | [Completed Iris run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/fhwu0vjq) |

The team's W&B project is **private** at the latest authenticated check. These links require project access. Checked-in evidence permits inspection and validation without team credentials. Anonymous W&B access remains a submission limitation.

For your own online runs, supply `WANDB_API_KEY` through a Colab secret or `.env`, and select an entity you can write to. Leave `WANDB_ENTITY` unset to use your account's default. Never put keys in notebook cells. The optional [VS Code env bridge](tools/vscode-env-bridge/README.md) transfers the local `.env` and source snapshot to a remote Colab kernel.

## Local verification

Use Python 3.11 or 3.12 in an activated virtual environment:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m benchmarks.verify_evidence --output tmp/evidence-validation.json
python tools/verify_notebook_execution.py
python report/build_tables.py
```

The notebook check executes default archive paths with HTTP requests and estimator fitting blocked. It does not certify a new Colab measurement. See [setup](docs/getting-started.md) and [report build instructions](report/README.md).

## Reproduction scope

- **Machine:** excluded from labeled main evaluation because the paper's eight-class target mapping is unavailable. UCI PRP interval hypotheses are documented separately. Coverage is 28/32 original main cases, or **28/28 eligible cases**.
- **Dataset definitions:** Ecoli and Pendigits differ from the paper's stated shapes. Segment and Letter variants are separately identified. Full paper equivalence is not claimed.
- **Author reference:** Pendigits/Letter runs timed out. Missing author scores remain unavailable.
- **Performance:** the current GDPC expansion has a cubic worst-case distance path. Ablation and Iris use single fits, so their timings do not establish statistically reliable speed rankings.
- **Delivery:** the team's updated instruction uses Jupyter/Colab. The original assignment mentions Marimo/Molab. The report discloses this substitution.

See the [submission audit](docs/SUBMISSION_AUDIT.md), [current results](docs/EXPERIMENT_RESULTS.md), and [Machine decision](docs/MACHINE_RECONSTRUCTION.md).

## Repository layout

```text
src/          Algorithms, data loaders, metrics, and tracking
configs/      Dataset definitions, experiment settings, and evidence selection
notebooks/    Four separate experiment notebooks
results/      Selected measurements, exact inputs, predictions, and manifests
report/       LaTeX source, generated tables, and report evidence index
benchmarks/   Experiment runners and independent evidence validation
tests/        Algorithm, protocol, authentication, and evidence checks
tools/        Notebook checks, packaging checks, and VS Code helper
docs/         Setup, protocol, results, and limitations
paper/        Original research paper
Report.pdf    Submission report
```

Credentials, environments, caches, scratch files, and superseded result copies stay outside the published file set. See [GitHub packaging](docs/GITHUB_PACKAGING.md).

## Team

| Member | Student ID | Assigned responsibilities |
| --- | --- | --- |
| Võ Tấn An | 24127318 | Project base, DPC, experiments 01/03/04, and final integration |
| Trịnh Tấn Phát | 24127485 | Data pipeline, GDPC, baselines and metrics, experiment 02, and report |

Responsibilities record the team's assignment of work. Measurement provenance is recorded separately in experiment manifests.
