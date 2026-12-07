# Project Architecture

```mermaid
flowchart TD
    A[UCI or synthetic data] --> B[Load and verify]
    B --> C[Preprocess]
    C --> X[Feature matrix X]
    C --> Y[Reference labels y]
    X --> D[GDPC / DPC / K-Means / FCM]
    D --> E[Predicted labels and diagnostics]
    E --> F[Metrics and comparison]
    Y --> F
    F --> G[Tables and figures]
    F --> H[Weights & Biases]
    G --> I[Google Colab and report]
```

Reference labels are not passed into GDPC fitting or used to choose its parameters. When a baseline requires a known cluster count, the comparison documents that extra information.

## Repository layout

```text
configs/       Dataset and experiment configuration
data/          Dataset source notes; large raw data is excluded from Git
paper/         Original paper and assignment source
src/           Loaders, clustering methods, metrics, tracking, and workflows
notebooks/     Four native Colab notebooks
results/       Selected archives, validation records, and experiment output
figures/       Generated figures
docs/          Setup, protocols, results, handoff, and assignment checklist
report/        Local LaTeX source and generated tables; intentionally ignored
```

The algorithms share `fit(X)` and `fit_predict(X)` interfaces so experiments can reuse loaders, evaluation, and artifact writing. See the [development guide](BASE.md) and [experimental protocol](experimental_protocol.md) for the current contracts and method choices.
