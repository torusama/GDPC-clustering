# Experiment index

Updated 10 December 2026. The selection in `configs/report_evidence.json` is shared
by the report, validators, and default notebook review paths.

| Experiment | Notebook | Selected evidence | W&B publication |
| --- | --- | --- | --- |
| 01: clustering quality | [01](../notebooks/01_clustering_performance.ipynb) | 28 eligible main cases, four excluded Machine records, eight separate supplemental cases | [Historical quality](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02: repeated runtimes | [02](../notebooks/02_runtime_comparison.ipynb) | 50 Colab timing measurements from 6 December | [Archive publication](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03: core-ratio ablation | [03](../notebooks/03_ablation_study.ipynb) | Ten configurations from the completed 10 December Colab run | [Completed run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/ysv6ckc4) |
| 04: Iris | [04](../notebooks/04_new_dataset.ipynb) | Four fits on all four features from the completed 10 December Colab run | [Completed run](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/fhwu0vjq) |

All four notebooks default to archive review with disabled tracking. Current
archive paths passed local Jupyter Run All with HTTP requests and estimator
fitting blocked. Saved outputs in active notebooks describe that review.
Original executed Colab 03/04 notebooks remain separately archived. Fresh
measurement modes require explicit selection and a Colab kernel. See the
[notebook guide](../notebooks/README.md) for Colab links and authentication.

The team W&B project is private. Checked-in measurements and inputs permit
independent review without credentials. W&B links require project access.

- Machine is excluded under the final core-scope decision because the paper
  target mapping is unavailable. Coverage is 28/32 original cases, all 28
  eligible cases. Ecoli/Pendigits definitions differ from the paper.
- Runtime comparisons apply within the selected CPU environment. GDPC returns
  one cluster at 4k and 10k, so time ratios must be read alongside quality.
- Ablation and Iris are single-seed, single-fit experiments.
- Original-author Pendigits/Letter executions timed out. Missing reference
  measurements remain unavailable.

See [quality evidence](EXPERIMENT01.md), [runtime evidence](EXPERIMENT02.md),
[supplemental evidence](EXPERIMENT03_04.md), and the [submission audit](SUBMISSION_AUDIT.md).
