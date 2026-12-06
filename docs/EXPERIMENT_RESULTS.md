# Experiment results

Updated 6 December 2026. Use the selected archives and manifests below as the source of numerical results; earlier summaries in this repository may describe superseded runs.

## Experiments

| Experiment | Selected evidence | Result and limits |
| --- | --- | --- |
| 01 — quality / Table 6 | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful main configurations, four Machine configurations blocked, and eight supplemental configurations. 36 prediction files and metrics were revalidated. Ecoli and Pendigits differ from the paper's stated data; Machine labels remain unverified. |
| 02 — runtime / Figure 9 | `results/experiment02_colab/20261206T075218409055/` | Colab CPU run `20261206T075218409055`: 50/50 measurements and 10/10 complete aggregates. GDPC is faster at all sizes, but returns one cluster at 4k and 10k, where ARI/NMI are zero. Treat this as a speed/quality trade-off under the recorded Colab setup, not a general acceleration claim. |
| 03 — core-ratio ablation | `results/kaggle/downloads/03-v1/results/experiment/` | Ten successful single-seed configurations across Zoo and Two Moons. ARI plateaus from ratio 0.7 in these runs; this does not establish a global optimum. |
| 04 — Iris | `results/kaggle/downloads/04-v1/results/experiment/` | Four successful single-seed fits. GDPC forms four clusters and marks eight samples as noise; the three baselines receive the known class count. |

Experiment 01 has 28/32 completed main cells; the four blocked cells belong to Machine. The separate eight-cell supplement contains Segment-19 and Letter Recognition checks; it does not replace the paper's Segment-18 or Pendigits rows.

## Tracking and publication

The shared Forge project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Online runs [Experiment 01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3) and [Experiment 02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd) are readable through the authenticated API. The selected final 01 archive and 03/04 archives are offline W&B runs (`8xdyq1qu`, `5ub62p5j`, `zp51lbrv`). Direct anonymous project access returned HTTP 403, so public visibility is unverified.

The [Colab notebooks 01/02](../notebooks/README.md) run from the public feature branch. Both were executed through Colab CLI in read-only mode, and 02 was also measured in a separate fresh-output run. Experiments 03/04 remain offline and are scheduled for Colab conversion in the follow-up change. See [remaining work](REMAINING_WORK.md).

## Reproduction notes

- DPC is implemented and no longer blocks Experiments 01/02 with `NotImplementedError`; the selected 02 timing archive records its source commit in `colab_run.json`.
- GDPC's 4k/10k one-cluster outcomes remain in the results. No threshold was retuned against labels to change them.
- Experiments 03/04 use one seed each. Their differences are descriptive results for the selected configurations.
- See [Experiment 01](EXPERIMENT01.md), [Experiments 03/04](EXPERIMENT03_04.md), and the [method protocol](experimental_protocol.md) for detailed provenance and configuration.
