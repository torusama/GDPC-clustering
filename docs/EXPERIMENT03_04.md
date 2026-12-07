# Experiments 03/04 — selected results and provenance

Experiments 03 and 04 have ten core-ratio configurations and four Iris method fits, respectively. Both use seed 42 and min–max preprocessing. Saved labels, metrics, source hashes, and dataset fingerprints passed the checks recorded in [validation_supplemental.json](../results/kaggle/validation_supplemental.json).

The source run environment was Kaggle CPU, Python 3.13.18, four logical CPUs, approximately 31.35 GiB RAM, NumPy 2.2.1, SciPy 1.17.1, and scikit-learn 1.8.0. Each 03/04 runtime is one fit per configuration; these measurements are not runtime benchmarks and should not be pooled with measurements from another host.

## Experiment 03 — Core-ratio ablation

The experiment varies only `core_ratio` across 0.3, 0.5, 0.7, 0.9, and 1.0. The reference ratio is 0.7. Zoo uses `dc=0.718`; Two Moons uses 2,000 samples, noise 0.05, and `dc=0.1`.

| Dataset | Ratio | ACC | ARI | NMI | Homogeneity | Clusters / noise | Core / boundary groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Two Moons | 0.3 | 0.650 | 0.505 | 0.533 | 0.772 | 4 / 0 | 8 / 20 |
| Two Moons | 0.5 | 0.935 | 0.886 | 0.873 | 0.994 | 3 / 0 | 13 / 15 |
| Two Moons | 0.7 | 1.000 | 0.998 | 0.994 | 0.994 | 2 / 0 | 19 / 9 |
| Two Moons | 0.9 | 1.000 | 0.998 | 0.994 | 0.994 | 2 / 0 | 25 / 3 |
| Two Moons | 1.0 | 1.000 | 0.998 | 0.994 | 0.994 | 2 / 0 | 25 / 3 |
| Zoo | 0.3 | 0.762 | 0.761 | 0.742 | 0.711 | 4 / 18 | 6 / 48 |
| Zoo | 0.5 | 0.772 | 0.779 | 0.757 | 0.725 | 4 / 17 | 11 / 43 |
| Zoo | 0.7 | 0.861 | 0.852 | 0.862 | 0.902 | 7 / 6 | 20 / 34 |
| Zoo | 0.9 | 0.861 | 0.852 | 0.862 | 0.902 | 7 / 6 | 20 / 34 |
| Zoo | 1.0 | 0.861 | 0.852 | 0.862 | 0.902 | 7 / 6 | 20 / 34 |

![Core-ratio ablation results](../results/kaggle/downloads/03-v1/results/experiment/ablation_study.png)

For these runs, lowering the ratio to 0.3 or 0.5 reduces ARI. Raising it from 0.7 to 0.9 or 1.0 does not improve the quality metrics. Zoo has a discrete density threshold that is unchanged at those ratios; on Two Moons, the core/boundary counts change while the final partition scores stay the same. Core-group counts and final clustering quality therefore need not move together. Two datasets and one seed cannot establish a universal or optimal ratio.

The generated Two Moons values differ from a Windows snapshot by at most `2.220446049250313e-16`; reference labels match exactly. Each ablation configuration uses the same Linux input matrix, so the within-study comparisons do not mix fingerprints.

## Experiment 04 — Iris

The Iris matrix has 150 samples and four min–max scaled features. GDPC and DPC use `dc=0.09868857211314684`, the 2nd percentile of positive pairwise distances fixed before viewing labels. GDPC receives no requested cluster count. DPC, K-Means, and FCM receive `k=3`. PCA is used only for visualization after fitting.

| Method | ACC | ARI | NMI | Homogeneity | Clusters / noise |
| --- | ---: | ---: | ---: | ---: | ---: |
| GDPC | 0.667 | 0.525 | 0.623 | 0.598 | 4 / 8 |
| DPC | 0.853 | 0.663 | 0.754 | 0.731 | 3 / 0 |
| K-Means | 0.887 | 0.716 | 0.742 | 0.736 | 3 / 0 |
| FCM | 0.893 | 0.729 | 0.743 | 0.740 | 3 / 0 |

![Iris metric comparison](../results/kaggle/downloads/04-v1/results/experiment/new_dataset_comparison.png)

![PCA view of the four-dimensional Iris partitions](../results/kaggle/downloads/04-v1/results/experiment/iris_pca.png)

GDPC scores lower than the baselines in this run and forms four clusters with eight noise points. The fixed label-free threshold does not recover the three reference species in this input. Because the baselines receive `k=3` and GDPC does not, this is not a fully symmetric comparison. PCA omits two dimensions and is not the sole evidence for quality.

## Archives and publication

| Experiment | Selected archive | Original run ID | Selected public W&B archive run |
| --- | --- | --- | --- |
| 03 | `results/kaggle/downloads/03-v1/results/experiment/` | Offline run `5ub62p5j` | [na699jsw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw) |
| 04 | `results/kaggle/downloads/04-v1/results/experiment/` | Offline run `zp51lbrv` | [yyqpuggw](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw) |

The W&B runs are labeled archive-only publications. They include the selected CSV tables, figures, manifest, and validation record; the publication step did not refit models. Separate Colab execution runs [26ksxfqc](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/26ksxfqc) and [gcjyw9qc](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/gcjyw9qc) remain in the project. Their fit timings come from a different environment and do not replace the selected report archives.

The native [Experiment 03 notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/03_ablation_study.ipynb) and [Experiment 04 notebook](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/04_new_dataset.ipynb) read the selected archives by default. They validate the manifest and saved outputs, show metrics and figures, and do not fit without explicit opt-in. See the [notebook index](../notebooks/README.md) for all four Colab links.
