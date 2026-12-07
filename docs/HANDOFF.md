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

All four experiment notebooks are native Colab notebooks; their anonymous links on the public branch were verified. Colab CLI executed Experiments 01/02 against their selected archives in read-only mode: Experiment 01 displayed 36 successful records and four blocked Machine records; Experiment 02 displayed 50/50 timing observations. Experiments 03/04 were executed from revision `052916a`: 10/10 ablation rows and 4/4 Iris rows loaded, archive manifests and hashes passed, and the saved figures displayed. All four notebooks are committed with their outputs. No W&B credentials or new model fits were used. See the [notebook index](../notebooks/README.md).

## Report and remaining limits

The LaTeX source, evidence index, generated tables, and local build outputs are under the ignored `report/` and `tmp/report-build/` directories. The source and evidence tables were checked against the assignment and selected archives. Tectonic rebuilt and rendered the local preview on 8 December: 11 pages total, with ten content pages and one references page; no clipping or overlap was visible. The root `Report.pdf` is preserved as-is. Phát will upload the source to Overleaf; review that export after it is available.

Known reproduction limits remain: Machine's original class labels are unverified; Ecoli and Pendigits source shapes differ from the paper; author-code Pendigits/Letter runs reached their recorded time budgets; and 03/04 each use a single seed. The only remaining delivery step is the final Overleaf export review after Phát uploads the source.
