# Experiment 02 — Colab runtime measurement

The selected measurement was run through Google Colab CLI on 6 December 2026. It completed 50 timed fits: five repeats for GDPC and DPC at each of five Two Moons sample sizes. Tracking was disabled during measurement. The output is immutable at [the Colab archive](../results/experiment02_colab/20261206T075218409055/). Its selected W&B archive-only publication is [run 1m49rggo](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo); publication added the saved tables and figure without refitting.

| Samples | GDPC mean ± SD (s) | GDPC ARI / NMI | GDPC clusters | DPC mean ± SD (s) | DPC ARI / NMI | DPC clusters |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,000 | 0.0550 ± 0.0175 | 0.9980 / 0.9943 | 2 | 0.0995 ± 0.0342 | 1.0000 / 1.0000 | 2 |
| 4,000 | 0.0798 ± 0.0032 | 0.0000 / 0.0000 | 1 | 0.1979 ± 0.0092 | 1.0000 / 1.0000 | 2 |
| 6,000 | 0.1323 ± 0.0122 | 0.9834 / 0.9652 | 2 | 0.3619 ± 0.0025 | 1.0000 / 1.0000 | 2 |
| 8,000 | 0.1624 ± 0.0076 | 0.9910 / 0.9792 | 2 | 0.5921 ± 0.0125 | 1.0000 / 1.0000 | 2 |
| 10,000 | 0.2277 ± 0.0634 | 0.0000 / 0.0000 | 1 | 0.9586 ± 0.2220 | 1.0000 / 1.0000 | 2 |

GDPC has lower mean fit time at every size in this run. It also forms one cluster at 4,000 and 10,000 samples, where ARI and NMI are zero. The timing advantage therefore comes with a quality limit under this configuration. Figure 9 has no exact tabular measurements, so this is a group measurement and not a direct numerical comparison to the paper.

## Run provenance

- Run ID: `20261206T075218409055`
- Colab CLI: 0.8.1; CPU Standard runtime, 2 logical CPUs, 13.6 GB RAM
- Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1, pandas 2.2.3, Matplotlib 3.10.0
- Source revision: `3444812ea7e487d319cd560dc858fa6ef9a0833c`
- Protocol: noise 0.05, seed 42, shuffle, min-max preprocessing, (d_c=0.1), GDPC core ratio 0.7, DPC (k=2), one warm-up then five timed repeats
- Archive: `results/experiment02_colab/20261206T075218409055/`

The run manifest and `colab_run.json` preserve the full per-fit records, environment, configuration, runtime identity, and source commit. The earlier local timing archive and its outputs were not replaced. See the [Colab notebook](../notebooks/README.md) and [current experiment index](experiments.md).
