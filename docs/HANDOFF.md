# Phát Work Handoff

Members: Võ Tấn An (24127318) and Trịnh Tấn Phát (24127485).

## Selected evidence

- Experiment 01: `results/experiment01_review/task06-kaggle-20261204-final/` — 28 successful main records, four blocked Machine records, and eight supplemental records. The validation summary is `validation_handoff.json`.
- Experiment 02: Colab run `20261206T075218409055` — 50/50 timing observations and 10/10 complete aggregates.
- Experiment 03: ten saved core-ratio configurations in `results/kaggle/downloads/03-v1/results/experiment/`.
- Experiment 04: four saved Iris fits in `results/kaggle/downloads/04-v1/results/experiment/`.
- An's 03/04 metrics, predictions, manifests, figures, sessions, and source/data hashes were reconciled with the supplemental validation record. The published W&B runs below contain these selected archives; no models were refit to publish them.

## Publication

The public Forge project is [`datamining-gdpc/gdpc-reproduction`](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction). Selected archive-only runs: [01](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c), [02](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo), [03](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw), and [04](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw). Anonymous project and run listing was verified.

All four experiment notebooks are native Colab notebooks; see the [notebook index](../notebooks/README.md). Experiments 03/04 read their selected archives by default and validate the recorded outputs. Their Colab CLI read-only execution remains to be completed after the public branch is available.

## Report and remaining limits

The LaTeX source, evidence index, generated tables, and local build outputs are under the ignored `report/` and `tmp/report-build/` directories. The root `Report.pdf` is preserved as-is. Phát will upload the source to Overleaf; review the exported PDF after it is available. The 11-page local preview contains ten content pages and one references page.

Known reproduction limits remain: Machine's original class labels are unverified; Ecoli and Pendigits source shapes differ from the paper; author-code Pendigits/Letter runs reached their recorded time budgets; and 03/04 each use a single seed.
