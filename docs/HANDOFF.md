# Phát work handoff

**Current delivery update, 10 December 2026:** all four active notebooks default
to archive review and passed local Jupyter Run All without credentials, HTTP
requests or estimator fits. Selected 03/04 evidence is from completed Colab runs
`ysv6ckc4` and `fhwu0vjq`. Their complete artifacts and original executed
notebooks are checked in. Fresh measurement modes require an explicit selection
and Colab. The team W&B project is private. See the [current notebook guide](../notebooks/README.md)
and [submission audit](SUBMISSION_AUDIT.md). Older handoff notes below retain their
historical context and do not define the current notebook defaults.

Members: Võ Tấn An (24127318), Trịnh Tấn Phát (24127485).

## Current implementation and evidence

- GDPC, DPC, K-Means, FCM, metrics, shared loaders, and experiment workflows are implemented. DPC no longer throws `NotImplementedError` in the comparison workflows.
- Experiment 01 selected archive: `results/experiment01_review/task06-kaggle-20261204-final/` — 28 main successes, four Machine blocked, eight supplemental results. Validation is in `validation_handoff.json`.
- Experiment 02: Colab run `20261206T075218409055`, with 50/50 successful measurements and 10/10 complete aggregates. The earlier local archive remains untouched.
- Experiment 03: ten configurations in `results/kaggle/downloads/03-v1/results/experiment/`.
- Experiment 04: four Iris fits in `results/kaggle/downloads/04-v1/results/experiment/`.
- An's 03/04 metrics, predictions, manifests, figures, sessions, and source/data hashes were checked against the supplemental validation record. Both tracking runs remain offline.

## Tracking and notebooks

The shared Forge W&B project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Online run links are [01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3) and [02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd). The selected final 01 and 03/04 evidence has offline run IDs; anonymous public visibility was not verified.

Colab notebooks 01/02 read saved results by default. A fresh run requires `GDPC_RUN_EXPERIMENT=1`; set `GDPC_RESULTS_DIR` to a new, empty output directory so existing evidence is preserved. `GDPC_REUSE_ARCHIVE` selects another saved archive. W&B can be disabled or set to offline through `WANDB_MODE`.

The updated [01](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/01_clustering_performance.ipynb) and [02](https://colab.research.google.com/github/torusama/GDPC-clustering/blob/main/notebooks/02_runtime_comparison.ipynb) notebooks run on Google Colab. Colab CLI completed 01/02 read-only Run All; it also ran the full 02 measurement batch. Converting the 03/04 notebooks is part of the follow-up change.

## Report and remaining limits

The report source, generator, selected evidence index, and local snapshots are under `report/`, which is intentionally gitignored. The updated source builds locally to an 11-page preview (10 content pages and one references page) at `tmp/report-build/main.pdf`. The repository's root `Report.pdf` was not replaced. The user will upload the source to Overleaf; its exported PDF still needs page-by-page review.

Remaining research limits are the unverified Machine paper labels; documented Ecoli/Pendigits source differences; the single-seed 03/04 studies; W&B anonymous visibility; 03/04 Colab conversion; and final Overleaf PDF review.
