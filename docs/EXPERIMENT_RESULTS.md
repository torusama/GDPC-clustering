# Experiment results

Updated 10 December 2026. `configs/report_evidence.json` owns the selected archives.
Experiments 03/04 now use the finished online Colab runs downloaded and independently
verified during the project audit. Historical files remain available for provenance.

## Experiments

| Experiment | Selected evidence | Result and limits |
| --- | --- | --- |
| 01 — quality / Table 6 | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful main configurations, four Machine configurations blocked, and eight supplemental configurations. 36 prediction files and metrics were revalidated. Ecoli and Pendigits differ from the paper's stated data; Machine labels remain unverified. |
| 02 — runtime / Figure 9 | `results/experiment02_colab/20261206T075218409055/` | Colab CPU run `20261206T075218409055`: 50/50 measurements and 10/10 complete aggregates. GDPC is faster at all sizes, but returns one cluster at 4k and 10k, where ARI/NMI are zero. Treat this as a speed/quality trade-off under the recorded Colab setup, not a general acceleration claim. |
| 03 — core-ratio ablation | W&B run `ysv6ckc4`, downloaded under `results/colab/experiment03/` | Ten verified Colab configurations. ARI plateaus from ratio 0.7 in these inputs. This does not establish a global optimum. |
| 04 — Iris | W&B run `fhwu0vjq`, downloaded under `results/colab/experiment04/` | Four verified Colab fits. GDPC forms four clusters and marks eight samples as noise. The baselines receive the known class count. |

Experiment 01 has 28/32 completed main cells; the four blocked cells belong to Machine. The separate eight-cell supplement contains Segment-19 and Letter Recognition checks; it does not replace the paper's Segment-18 or Pendigits rows.

## Tracking and publication

The shared project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction).
Selected archive publications are `sp9lco5c` for 01 and `1m49rggo` for 02.
Fresh Colab runs [03](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/ysv6ckc4)
and [04](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/fhwu0vjq)
are finished and online. Authenticated artifact downloads succeeded. Project
metadata confirms the team project is private, so anonymous access is unavailable.

The downloaded complete 03/04 artifacts include labels, exact input matrices,
figures, analysis, source/config and ZIP. The original executed notebooks remain in
`results/colab/submitted_notebooks/20261210/`, with original measurements and images
preserved. Active notebooks have English text and explicit review/measurement
modes. All four default reviews passed local Jupyter execution with HTTP requests
and estimator fitting blocked. These review outputs add no cloud measurements. See the
[project audit](SUBMISSION_AUDIT.md) and [run details](EXPERIMENT03_04.md).

## Reproduction notes

- DPC is implemented and no longer blocks Experiments 01/02 with `NotImplementedError`; the selected 02 timing archive records its source commit in `colab_run.json`.
- GDPC's 4k/10k one-cluster outcomes remain in the results. No threshold was retuned against labels to change them.
- Experiments 03/04 use one seed each. Their differences are descriptive results for the selected configurations.
- See [Experiment 01](EXPERIMENT01.md), [Experiments 03/04](EXPERIMENT03_04.md), and the [method protocol](experimental_protocol.md) for detailed provenance and configuration.
