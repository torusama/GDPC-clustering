# Selected experiment results

The report tables use the archived measurements listed below. The archives and manifests preserve the exact configuration and environment; earlier summaries may refer to superseded runs.

| Experiment | Selected archive | Results and limits |
| --- | --- | --- |
| 01 — Quality / Table 6 | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful main configurations, four blocked Machine records, and eight supplemental records. Saved labels and metrics were validated. Ecoli and Pendigits use documented source representations that differ from the paper; Machine labels remain unverified. |
| 02 — Runtime / Figure 9 | `results/experiment02_colab/20261206T075218409055/` | Colab CPU: 50/50 successful timed fits and 10/10 complete aggregates. GDPC is faster at all five sizes, but returns one cluster at 4,000 and 10,000 samples, where ARI/NMI are zero. Interpret this as a speed/quality trade-off for the recorded setup. |
| 03 — Core-ratio ablation | `results/kaggle/downloads/03-v1/results/experiment/` | Ten validated single-seed configurations on Zoo and Two Moons. ARI plateaus from ratio 0.7 in these runs; this does not establish a global optimum. |
| 04 — Iris | `results/kaggle/downloads/04-v1/results/experiment/` | Four validated single-seed fits. GDPC forms four clusters and marks eight points as noise. The three baselines receive the known class count. |

Experiment 01's eight supplemental Segment-19 and Letter rows remain separate from the paper matrix; they do not replace Segment-18 or Pendigits. Experiment 02's timing records use one Colab CPU environment and five repeats per method and sample size. Experiments 03/04 use one seed and one fit per configuration.

## W&B publication

The shared [Forge W&B project](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction) is public. Anonymous GraphQL access listed the project and each selected archive run. The published runs contain the selected tables, figures, configurations, and provenance; they are archive-only exports and did not refit models.

| Experiment | Selected public W&B archive run |
| --- | --- |
| 01 | [sp9lco5c](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c) |
| 02 | [1m49rggo](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo) |
| 03 | [na699jsw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 | [yyqpuggw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

Historical online runs 01/02 remain in the project, but their result batches do not match the selected report archives. Additional Colab execution runs for 03/04 remain available; the selected archive runs above preserve the exact report timings and figures.

## Colab notebooks

All four notebooks are native `.ipynb` files linked from the [notebook index](../notebooks/README.md). The default path reads the selected archive and requires neither a W&B credential nor a new model fit. Experiments 03/04 validate their manifests, result rows, expected figures, prediction references, and the saved-label/hash validation record before displaying results.

## Reproduction limits

- DPC is implemented and no longer blocks the comparison workflows with `NotImplementedError`.
- GDPC's one-cluster results at 4,000 and 10,000 Two Moons samples remain in the selected runtime evidence.
- Machine's paper labels are not verified. Ecoli and Pendigits have documented source-shape deviations.
- Author-code runs for Pendigits and Letter timed out within the allocated budgets; timeout is not evidence that a longer run would fail.
- The supplemental studies are single-seed observations and do not estimate between-seed variability.
- The root `Report.pdf` is an earlier export. The updated source must be exported through Overleaf and the final PDF reviewed before submission.

For individual configurations and protocols, see [Experiment 01](EXPERIMENT01.md), [Experiment 02](EXPERIMENT02.md), [Experiments 03/04](EXPERIMENT03_04.md), and the [experimental protocol](experimental_protocol.md).
