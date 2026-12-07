# Getting started

The project targets Python 3.9 or newer. Experiment configurations are in `configs/`; saved measurements and manifests are under `results/`.

## Local Python environment

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

## Google Colab notebooks

Open a notebook from the [experiment index](../notebooks/README.md) and select **Run all**. The first cell checks out the public project branch and installs `requirements-colab.txt`. By default, each notebook reads its committed result archive and displays its tables, figures, and provenance. This path does not fit models and does not need a W&B API key.

The teaching assistant approved Google Colab instead of Molab for this group because its new Molab account was waitlisted.

## Optional fresh fits

Experiments 03/04 fit new models only when `GDPC_RUN_PENDING=1` is explicitly set and `GDPC_RESULTS_DIR` points to a path that does not exist. Set `GDPC_REUSE_ARCHIVE` to view another saved archive. The default notebook path and the selected evidence are read-only.

Batch workflows use `src.experiment_workflows.run_experiment`. Tracking is disabled by default. The selected W&B archive runs contain saved tables, figures, configuration, and provenance; they were published without refitting. Keep API credentials in a local credential store and out of the repository.

For metric definitions, timing scope, and parameter decisions, see the [experimental protocol](experimental_protocol.md). Dataset sources and hashes are summarized in [data/README.md](../data/README.md).
