# GitHub submission checklist

This checklist applies the team's updated instruction to use separate Jupyter
notebooks on Colab. The original assignment copy mentions Marimo/Molab, so the
substitution is disclosed in the README and report.

## Keep in the public repository

| Folder or file | Purpose |
| --- | --- |
| `README.md`, `Report.pdf` | Required submission index and reviewed root report |
| `paper/paper.pdf` | Required original paper |
| `src/`, `configs/`, `requirements*.txt`, `pyproject.toml` | Implementation, scope, parameters and setup |
| `notebooks/` | Four separate Colab experiment notebooks, with English text |
| `report/` | Editable LaTeX source, generated report tables and evidence index |
| `tests/`, `benchmarks/`, `tools/vscode-env-bridge/` | Verification and reproducible execution support |
| `docs/` | Assignment copy, protocol, scientific limitations and audit |
| Selected `results/` inputs, labels, CSVs, manifests and source snapshots | Evidence needed to reproduce report validation from a fresh clone |
| `figures/`, `.env.example`, `.gitignore`, `.gitattributes` | Figures, safe setup template and repository rules |

The exact measurement selection is `configs/report_evidence.json`. Keep the final
Experiment 01 review, existing Colab timing batch, fresh Colab 03/04 artifacts,
portable input snapshots and Machine scope decision. Preserve historical fixtures
and source evidence referenced by tests. Do not blanket-ignore `results/` or `report/`.
The largest selected prediction JSON is about 15.5 MiB and is needed for metric
verification. It is not a duplicate to remove without changing the evidence design.

## Keep local, do not upload

| Folder or file | Reason |
| --- | --- |
| `.env`, `.env.*` except `.env.example` | Credentials |
| `.venv/`, `venv/`, `node_modules/`, caches | Reinstallable dependencies and generated state |
| `tmp/`, `temp/`, `.pytest_cache/`, `__pycache__/`, `__marimo__/` | Scratch work and execution caches |
| `data/raw/`, `data/processed/` except placeholders | Regenerable caches. Source URLs are documented and selected exact inputs are archived separately. |
| `report-source.zip`, LaTeX intermediates and `*.vsix` | Local packaging/build copies of already published sources |
| `results/experiment01_extension/` | Superseded measured exports, including an earlier distinct exploratory run |
| `results/experiment01_review/task06-available-results-20261204/` | Superseded review with the same 36 prediction vectors as the selected final review |
| `results/experiment01_review/task06-extended-budget-20261204-interim/` | Superseded review with the same 36 prediction vectors as the selected final review |
| `results/colab/maintenance/` | Local cleanup and maintenance logs |

The three old Experiment 01 directories total approximately 86.7 MiB. They stay
on disk for local history. `.gitignore` prevents new additions, and their 248 old
tracked entries have been removed from the next-commit index in this checkout.
Index removal does not delete local files or rewrite old Git history.

An internal task spreadsheet is optional. Its responsibilities are recorded in
the README, so a removed `paper/TASK.xlsx` must not leave a broken submission link.

## Checks against the assignment

| Requirement | Current assessment |
| --- | --- |
| Member names, student IDs and responsibilities | Present in the root README |
| Paper PDF and root IEEE report | Present. Report has 11 body pages plus references, with ten bibliography entries |
| At least two core experiments, including main comparison | Quality comparison plus repeated Colab runtime experiment are documented |
| Self-designed ablation and new dataset | Colab 03 has ten configurations. Colab 04 has four Iris methods |
| At least three clustering metrics and paper-relative deviations | ACC, ARI, NMI and Homogeneity, with relative-error tables where defined |
| Method explanation, pipeline, critical analysis and extensions | Present in the report with numbered equations, original flowchart and qualified claims |
| Honest reproduction scope | Machine is excluded by a final recorded decision. Coverage is 28/32 original main cases, all 28 eligible cases |
| Public per-notebook and W&B mapping | Links exist. Authenticated metadata confirms the team project is private |
| Clean Run All for the final notebook versions | All four default archive reviews passed local Jupyter Run All without credentials, HTTP or fits. Original 03/04 Colab executions remain preserved separately |
| Hosted links reflect the final local version | Hosted links use main. Inspect the published commit and notebook versions |

## Remaining handoff requirements

1. Anonymous W&B access remains unavailable because the team project is private.
   Checked-in evidence supports review without team credentials.
2. Fresh measurement modes are explicit and keep the declared algorithms.
   No new Colab execution of the revised setup is claimed. The saved original
   03/04 executions establish the selected measurements, while
   `results/colab/notebook_execution_validation.json` records current local review execution.
3. Hosted Colab links use `main`. Confirm that the published commit contains the reviewed notebooks and evidence.

The documented dataset differences and author-code timeouts remain scientific
limitations rather than pending requests to invent labels or rerun Machine.

## Package verification

The prospective publication set was copied into an isolated scratch directory
without `.env`, `data/raw/` caches, temporary author packages or duplicate reviews.
All 244 Python tests passed there. Selected evidence validation, report-table
generation and all four default notebook reviews also passed. The file set is
about 43 MiB and contains no file above
[GitHub's ordinary 100 MiB file limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
The entry-point link check and credential scan found no issues. This verifies the
package and local archive review. It does not certify anonymous W&B access or a
new Colab execution of the revised optional measurement setup.

To repeat the file-set and isolated-copy checks:

```bash
python tools/check_github_package.py --run-checks
```

The receipt is `results/colab/github_package_validation.json`. Large-file history
was not rewritten, and nothing was committed or pushed during this preparation.
