# Results

This directory contains measured experiment outputs, validation records, and run manifests. Use the archive paths and limitations in [the current results summary](../docs/EXPERIMENT_RESULTS.md) before interpreting a CSV.

`configs/report_evidence.json` selects the authoritative directories:

- Experiment 01: `experiment01_review/task06-kaggle-20261204-final/`.
- Experiment 02: `experiment02_colab/20261206T075218409055/`.
- Experiments 03/04: the verified online Colab artifacts under `colab/experiment03/`
  and `colab/experiment04/`.
- Portable quality input snapshots: `an_verification/20261210/inputs/`.
- Machine investigation and final exclusion decision: `machine_reconstruction/`.

These selected inputs, predictions, CSVs, manifests and source snapshots must be
published so the report can be verified from a fresh clone. Historical Kaggle
fixtures used by tests and author timeout evidence remain available. The directory
name of a historical measurement does not make Kaggle the active execution platform.

Three superseded Experiment 01 export/review copies are local only and ignored:
`experiment01_extension/`, `experiment01_review/task06-available-results-20261204/`
and `experiment01_review/task06-extended-budget-20261204-interim/`. Keep selected
evidence instead of uploading duplicate copies. `colab/maintenance/` contains local
cleanup logs rather than scientific results and is also ignored.

New runs must write a separate output directory rather than replacing selected evidence.
