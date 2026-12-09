# Selected experiment results

The report uses the selected archives below. Each archive preserves its configuration, environment, and data provenance; the notebooks display saved results by default.

| Experiment | Selected evidence | Summary |
| --- | --- | --- |
| 01 — Quality | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful main configurations, four blocked Machine rows, and eight separate supplemental records. Ecoli and Pendigits differ from the paper's reported data shapes. |
| 02 — Runtime | `results/experiment02_colab/20261206T075218409055/` | 50 timed fits across five sample sizes. GDPC is faster in this run but returns one cluster at 4,000 and 10,000 samples, with zero ARI/NMI. |
| 03 — Ablation | `results/kaggle/downloads/03-v1/results/experiment/` | Ten single-seed configurations across Zoo and Two Moons; metrics plateau at ratios 0.7–1.0 for these runs. |
| 04 — Iris | `results/kaggle/downloads/04-v1/results/experiment/` | Four single-seed method fits. GDPC forms four clusters and marks eight points as noise; the baselines receive `k=3`. |

## Limits

- Machine remains blocked because the paper's eight-class labels are not verified. A UCI PRP-range partition is documented separately and is not treated as the paper's result.
- Author-code comparisons for Pendigits and Letter timed out within the available budgets; this does not show that longer runs would fail.
- Experiments 03/04 use one seed and one fit per configuration, so they do not estimate between-seed variability.
- Experiment 02 measures estimator fitting on one Colab CPU environment. Its speed results must be read together with cluster counts and quality metrics.

For per-run tables, figures, and public W&B links, see the [notebook index](../notebooks/README.md). Parameter choices are in the [experimental protocol](experimental_protocol.md); source files and hashes are in the [dataset guide](../data/README.md).
