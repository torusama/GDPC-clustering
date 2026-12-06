# Phát work handoff

Members: Võ Tấn An (24127318), Trịnh Tấn Phát (24127485).

## Current implementation and evidence

- GDPC, DPC, K-Means, FCM, metrics, shared loaders, and experiment workflows are implemented. DPC no longer throws `NotImplementedError` in the comparison workflows.
- Experiment 01 selected archive: `results/experiment01_review/task06-kaggle-20261204-final/` — 28 main successes, four Machine blocked, eight supplemental results. Validation is in `validation_handoff.json`.
- Experiment 02: 50 saved measurements in `results/runtime_runs.csv`, with its selected run manifest in `results/manifests/20261130T162756826759.json`.
- Experiment 03: ten configurations in `results/kaggle/downloads/03-v1/results/experiment/`.
- Experiment 04: four Iris fits in `results/kaggle/downloads/04-v1/results/experiment/`.
- An's 03/04 metrics, predictions, manifests, figures, sessions, and source/data hashes were checked against the supplemental validation record. Both tracking runs remain offline.

## Tracking and notebooks

The shared Forge W&B project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Online run links are [01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/0atxv3g3) and [02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sal4eejd). The selected final 01 and 03/04 evidence has offline run IDs; anonymous public visibility was not verified.

Notebook 01 reads the selected quality archive by default. Notebook 02 reads the saved runtime archive by default. A fresh run requires `GDPC_RUN_EXPERIMENT=1`; set `GDPC_RESULTS_DIR` to a new, empty output directory so existing evidence is preserved. `GDPC_REUSE_ARCHIVE` selects another saved archive. W&B can be disabled or set to offline through `WANDB_MODE`.

The edited notebooks export locally and are published with session outputs on branch `feat/implement-phat-assigned-work`: [01 Molab preview](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/01_clustering_performance.py), [02 Molab preview](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/implement-phat-assigned-work/notebooks/02_runtime_comparison.py). Both public pages load saved outputs. Molab new-account registration is currently waitlisted, so hosted Run All remains unverified. Do not change the 03/04 publication links/status.

## Report and remaining limits

The report source, generator, selected evidence index, and local snapshots are under `report/`, which is intentionally gitignored. The updated source builds locally to an 11-page preview (10 content pages and one references page) at `tmp/report-build/main.pdf`. The repository's root `Report.pdf` was not replaced. The user-authorized source push to Overleaf project `[DM] GDPC` was declined at the confirmation step twice; no remote file changed. Do not attempt another write without a new user request. The Overleaf export still needs page-by-page review.

Remaining research limits are the unverified Machine paper labels; documented Ecoli/Pendigits source differences; the single-seed 03/04 studies; and the 02 timing batch's missing source hash and earlier DPC revision. Molab hosted Run All, W&B anonymous visibility, and the final Overleaf PDF are still open external checks.
