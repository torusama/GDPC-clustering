# Getting started

Use Python 3.11 or 3.12 for local review. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate with `.venv\Scripts\Activate.ps1` instead.

## Review saved results

Open a notebook from the [notebook index](../notebooks/README.md) in Google Colab. Keep `RUN_MODE = "archive"` and `TRACKING_MODE = "disabled"`, then select **Run all**. Setup downloads the repository and installs dependencies; result review needs no W&B credentials, external dataset download or model fit. Experiments 03/04 use scratch copies when regenerating plots.

To validate locally:

```bash
python -m benchmarks.verify_evidence --output tmp/evidence-validation.json
python tools/verify_notebook_execution.py
```

The notebook check blocks HTTP requests and model fitting. Its output is an archive review, not a new Colab measurement.

## Measure new results

Use a Colab CPU kernel and set `RUN_MODE = "run"`. Set `OUTPUT_DIR` to a new directory or leave it unset for a timestamped destination. Tracking can be `disabled`, `offline`, or `online`. New 03/04 runs freeze source and configuration before fitting; existing results are preserved. Historical archives are required only for review mode.

For online tracking, use your own writable project/entity and provide `WANDB_API_KEY` through a Colab secret or local `.env`. The optional [VS Code env bridge](../tools/vscode-env-bridge/README.md) transfers permitted settings and source to Colab. Do not place credentials in notebook cells. Retry only the final upload cell after a network failure; it verifies and reuses the original measurement snapshot. Legacy runs without a snapshot cannot use this publisher.

Download new results before the runtime expires. See the [protocol](experimental_protocol.md) for parameter and timing definitions.
