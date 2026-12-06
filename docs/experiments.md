# Experiment index

Updated 6 December 2026. Run IDs, archives, and current limits are listed below; use the linked CSVs and manifests for exact values.

| Experiment | Notebook | Selected evidence | Tracking / publication |
| --- | --- | --- | --- |
| 01 — Clustering quality / Table 6 | [01 on Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | 28 main successes, four Machine blocked, eight supplemental rows. [Archive and validation](EXPERIMENT01.md). | Historical online W&B run [0atxv3g3](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3); selected final run is offline. |
| 02 — Runtime / Figure 9 | [02 on Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | 50/50 Colab measurements in [the Colab archive](../results/experiment02_colab/20261206T075218409055/). | Historical online W&B run [sal4eejd](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd); selected Colab run has tracking disabled. |
| 03 — Core-ratio ablation | [03 source](../notebooks/03_ablation_study.py) | Ten validated single-seed configurations. [Results](EXPERIMENT03_04.md). | W&B run `5ub62p5j` is offline; Colab conversion is pending in the follow-up change. |
| 04 — Iris | [04 source](../notebooks/04_new_dataset.py) | Four validated single-seed fits. [Results](EXPERIMENT03_04.md). | W&B run `zp51lbrv` is offline; Colab conversion is pending in the follow-up change. |

The shared Forge project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). The online 01/02 runs were read through the authenticated API; anonymous public access returned HTTP 403. The 01/02 Colab notebooks use saved results by default; the CLI ran both read-only and generated the 02 Colab archive. The 03/04 notebooks remain for Colab conversion in the follow-up change.

## Reading the evidence

- 01 main results: 28 of 32 configurations completed; Machine remains blocked. Eight supplemental Segment-19 and Letter rows stay separate from the paper matrix.
- 02 has five measured repeats per algorithm/size. GDPC is faster in the selected archive but returns one cluster at 4k and 10k; read runtime with ARI/NMI and cluster counts.
- 03/04 use one seed per configuration; they are descriptive results for the selected settings.
- See the [detailed results and limits](EXPERIMENT_RESULTS.md), [run protocol](experimental_protocol.md), and [remaining integration tasks](REMAINING_WORK.md).
