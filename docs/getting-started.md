# Getting started

The package requires Python 3.9 or newer. Experiment configuration is in `configs/`; saved measurements and manifests are in `results/`.

## Local environment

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

## Colab notebooks

Open a notebook from the [experiment index](../notebooks/README.md) and select **Run all**. The first cell prepares the project and installs `requirements-colab.txt`. The default run reads the selected archive and displays its results, figures, and provenance; it does not fit models or require W&B credentials.

Fresh fits require the explicit run setting and a new output directory documented in the selected notebook. Use the [experimental protocol](experimental_protocol.md) for parameter, metric, and timing definitions.
