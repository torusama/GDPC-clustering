# IEEE report source

`main.tex` is the IEEEtran source. `build_tables.py` snapshots the selected experiment CSVs and figures, writes generated table fragments under `data/`, and records selected paths and SHA-256 hashes in `evidence.json`. These report artifacts are local and intentionally gitignored.

## Local source preview

From the repository root, regenerate the report data and compile into a temporary output directory:

```bash
python report/build_tables.py
tectonic report/main.tex --outdir tmp/report-build --keep-logs --keep-intermediates
```

The local preview is for source/layout checks and does not replace the team's Overleaf PDF. The latest local Tectonic preview compiled to 11 pages: 10 content pages including tables and one references page. The root `Report.pdf` is unchanged. The user will upload this local source to Overleaf; the exported PDF still needs visual review on every page.

The current preview has 10 content pages and one references page. The Iris summary table flows with its section text; the added validity audit documents implementation, metric, dataset, benchmark, and reproducibility limits. Compilation succeeds with several `underfull \hbox` warnings around long run identifiers and dense text. Tectonic warns that the local Times New Roman font path can affect portability; the PDF rendered without clipping in the inspected pages.
