# Experiment index

Updated 6 December 2026. Run IDs, archives, and current limits are listed below; use the linked CSVs and manifests for exact values.

| Experiment | Notebook | Selected evidence | Tracking / publication |
| --- | --- | --- | --- |
| 01 — Clustering quality / Table 6 | [01](../notebooks/01_clustering_performance.py) | 28 main successes, four Machine blocked, eight supplemental rows. [Archive and validation](EXPERIMENT01.md). | [Public Molab preview](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.py); historical online run [0atxv3g3](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3); selected final run is offline. |
| 02 — Runtime / Figure 9 | [02](../notebooks/02_runtime_comparison.py) | 50 measurements across five sizes in [runtime CSVs](../results/README.md). | [Public Molab preview](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.py); historical online run [sal4eejd](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd); selected archive is offline. |
| 03 — Core-ratio ablation | [03](../notebooks/03_ablation_study.py) | Ten validated single-seed configurations. [Results](EXPERIMENT03_04.md). | W&B run `5ub62p5j` is offline; Molab link/status remains unchanged. |
| 04 — Iris | [04](../notebooks/04_new_dataset.py) | Four validated single-seed fits. [Results](EXPERIMENT03_04.md). | W&B run `zp51lbrv` is offline; Molab link/status remains unchanged. |

The shared Forge project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). The online 01/02 runs were read through the authenticated API; anonymous public access returned HTTP 403. The updated 01/02 static previews are public on the feature branch and include session outputs. Molab new-account registration is currently waitlisted; hosted Run All is not verified. The 03/04 Molab links/status remain unchanged.

## Reading the evidence

- 01 main results: 28 of 32 configurations completed; Machine remains blocked. Eight supplemental Segment-19 and Letter rows stay separate from the paper matrix.
- 02 has five measured repeats per algorithm/size. GDPC is faster in the selected archive but returns one cluster at 4k and 10k; read runtime with ARI/NMI and cluster counts.
- 03/04 use one seed per configuration; they are descriptive results for the selected settings.
- See the [detailed results and limits](EXPERIMENT_RESULTS.md), [run protocol](experimental_protocol.md), and [remaining integration tasks](REMAINING_WORK.md).
