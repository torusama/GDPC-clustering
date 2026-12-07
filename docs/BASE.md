# Development Guide

This guide records the current project contracts. For installation and notebook commands, see [Getting Started](getting-started.md). For the official grading requirements, see the [English assignment checklist](assignment.md).

## Repository contracts

- `load_dataset(name, **options)` returns a `DatasetBundle` containing features `X`, reference labels `y` when available, and source/preprocessing metadata. `X` is a finite numeric matrix; reference labels must not be passed to a model's `fit` method.
- Clusterers implement `fit(X)` and `fit_predict(X)`. A fitted result may include labels, centres, and algorithm metadata. `-1` denotes noise where the method supports it. Never assume the predicted cluster count equals the class count.
- `evaluate_clustering(y_true, y_pred)` reports ACC, ARI, NMI, and homogeneity. ACC uses Hungarian matching. Noise and unmatched clusters remain in the evaluation rather than being silently dropped.
- `run_clustering(model, dataset)` times `fit_predict` and performs evaluation outside the timer. Data loading, preprocessing, plotting, and tracking are excluded.
- Tracking is disabled by default. Offline and online W&B modes are explicit. Credentials belong in local environment configuration and must not be committed.

## Experiment and evidence rules

- Save effective configuration, seed, data source, fingerprint, environment, status, and source hashes with each result archive.
- Keep blocked, failed, and ambiguous rows visible with missing metrics; do not invent a score or runtime.
- A comparison must identify when a baseline receives the known class count and GDPC does not.
- Use a fresh output directory for new fits. Never overwrite selected evidence.
- Keep original author code isolated for comparison. The team's implementation remains independent.

Current method definitions and tie policies are documented in the [experimental protocol](experimental_protocol.md) and [DPC implementation note](DPC.md). Repository status and known limitations are in [Remaining Work](REMAINING_WORK.md).
