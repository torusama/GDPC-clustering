# Experiment notebooks

| Notebook | Colab | Scope | Selected evidence |
| --- | --- | --- | --- |
| 01 — Clustering performance | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.ipynb) | Table 6 quality comparison | 28 main successes, four Machine rows blocked, eight supplemental records. |
| 02 — Runtime comparison | [Open in Colab](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.ipynb) | Figure 9 runtime comparison | Colab run `20261206T075218409055`; 50/50 measurements succeeded. |
| 03 — Core-ratio ablation | [Source](03_ablation_study.py) | Zoo and Two Moons | Ten validated single-seed configurations; Colab conversion is in the follow-up change. |
| 04 — Iris | [Source](04_new_dataset.py) | Four-method new-data comparison | Four validated single-seed fits; Colab conversion is in the follow-up change. |

The 01/02 Colab notebooks read saved archives by default. Experiment 02 uses a separate, immutable Colab archive so it does not replace earlier timing evidence. Fresh fits require the explicit `GDPC_RUN_EXPERIMENT=1` setting and a new output directory. See the [run protocol](../docs/experimental_protocol.md), [Colab run record](../docs/EXPERIMENT02.md), and [current results](../docs/EXPERIMENT_RESULTS.md).
