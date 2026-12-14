# Experiment notebooks

The first code cell in every notebook contains `RUN_MODE`, `TRACKING_MODE`,
`OUTPUT_DIR`, and `REPOSITORY_BRANCH`.

| Notebook | Open in Colab | Selected evidence |
| --- | --- | --- |
| [01 · Clustering quality](01_clustering_performance.ipynb) | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/01_clustering_performance.ipynb) | Historical quality archive: 28 main successes, 4 excluded Machine entries, 8 separate supplemental records |
| [02 · Runtime comparison](02_runtime_comparison.ipynb) | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/02_runtime_comparison.ipynb) | 50 Colab measurements from 6 December |
| [03 · Core-ratio ablation](03_ablation_study.ipynb) | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/03_ablation_study.ipynb) | 10 December Colab run: Zoo/Two Moons × five ratios, reference 70% |
| [04 · Iris evaluation](04_new_dataset.ipynb) | [Open](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/04_new_dataset.ipynb) | 10 December Colab run: four algorithms on all four features, PCA only for display |

## Review without credentials

1. Open a Colab link and connect to a CPU runtime.
2. Keep `RUN_MODE = "archive"` and `TRACKING_MODE = "disabled"`.
3. Select **Runtime → Run all**.

Setup clones `main` and installs runtime dependencies. Subsequent cells read
checked-in evidence, display tables/figures, and perform their validation. No W&B
login or external dataset download is needed. This reviews saved measurements.
The independent validator checks all selected labels and exact inputs:

```bash
python -m benchmarks.verify_evidence
```

03/04 copy selected archives into new scratch directories under `tmp/` before
regenerating plots. Original artifacts and executed notebooks in
`results/colab/submitted_notebooks/20261210/` remain unchanged.

## Measure again on Colab

1. Select a Google Colab CPU kernel in Colab web or VS Code.
2. Set `RUN_MODE = "run"` in the first code cell.
3. Choose tracking: `"disabled"` saves locally, `"offline"` records a W&B offline
   run, and `"online"` uploads to W&B.
4. Run all cells, save the notebook, and download results before runtime expiry.

Each execution creates a timestamped directory under `results/experimentNN_notebook/`.
Alternatively, set `OUTPUT_DIR` to a new path. 01/03/04 reject existing directories.
02 accepts a new or empty directory. Measurement mode requires Colab and never
silently falls back to historical results.

The full quality comparison includes large Pendigits/Letter inputs and can take
a long time. Machine remains excluded without its target mapping. Notebook 02
repeats the full configured timing benchmark. 03/04 retain the declared protocols.

## Online W&B authentication

Anonymous project and selected-run access was verified on 14 December 2026. New runs can use your own account and project:

- **Colab web:** add a `WANDB_API_KEY` secret and enable notebook access. In
  03/04, set `WANDB_PROJECT` and optionally `WANDB_ENTITY` in the first cell.
  The default entity is your account's default. For 01/02, configure these as
  environment variables before measuring, or use a `.env` in the runtime checkout.
- **VS Code + Colab:** install the [env bridge](../tools/vscode-env-bridge/README.md),
  reload the window once, and use `.env` in the local workspace root. The helper
  transfers permitted settings and current source to the remote runtime. A
  remote kernel cannot directly read your PC's files.
- **Local archive review:** no key or `.env` is needed.

Copy [`.env.example`](../.env.example) only if `.env` does not already exist.
Choose an entity you can write to. Missing keys and failed logins produce an
explicit error before fitting, without an interactive W&B menu.

The final cell of an online 03/04 run uploads validated metrics, single-fit
runtimes, figures, findings, exact NPZ inputs, labels, source/configuration, and
a ZIP to the same W&B run. If upload fails after fitting, retry that cell alone.
New 03/04 measurements freeze source and configuration before fitting. Upload retries verify that snapshot and do not copy changed checkout source into the measured record. A missing or damaged snapshot stops publication before connecting to W&B. Archive mode never uploads. Disabled/offline tracking does not claim an online
publication.

See the [protocol](../docs/experimental_protocol.md), [results](../docs/EXPERIMENT_RESULTS.md),
and [setup guide](../docs/getting-started.md).
