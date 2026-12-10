# Setup and execution

## Local development

Use Python 3.11 or 3.12 and install the development dependencies in an isolated
environment:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m pytest -q
```

Activate `.venv` first, or invoke its Python executable explicitly. On Windows it
is `.venv/Scripts/python.exe`. On Linux/macOS it is `.venv/bin/python`.
Tests use temporary fixtures or retained evidence and do not require the team's
private `.env`, cached raw downloads or a W&B login.

## Colab notebooks

Open the [notebook index](../notebooks/README.md) and choose a Google Colab kernel.
All four notebooks default to `RUN_MODE = "archive"` with tracking disabled.
Run All reviews selected evidence without credentials or external dataset downloads.
Set `RUN_MODE = "run"` in the first cell for new measurements on a Colab CPU
kernel. Select `TRACKING_MODE = "online"` to publish to your own W&B project.
Disabled tracking requires no key. See the [notebook guide](../notebooks/README.md).
The full quality comparison can be slow because it includes large datasets.
The default archive paths were executed end to end in local Jupyter with HTTP
requests and estimator fitting blocked. This does not certify a new cloud run.

## Verify saved results

```bash
python -m benchmarks.verify_evidence --output tmp/evidence-validation.json
python report/build_tables.py
```

These checks use selected saved predictions and exact inputs, without fitting
models. `configs/report_evidence.json` owns the selection. Source dataset URLs
and preprocessing choices are recorded by the loaders and manifests. Generated
raw/processed caches remain local. See the [data guide](../data/README.md).

The root [Report.pdf](../Report.pdf) is the reviewed IEEE report. Its source is
in [report/](../report/README.md). Building the PDF requires Tectonic or another
compatible XeLaTeX toolchain, but running Python does not.

Before publication, follow [the GitHub checklist](GITHUB_PACKAGING.md). Public
repository and W&B links must be checked without using the team's credentials.
