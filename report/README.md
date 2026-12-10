# IEEE report

`main.tex` builds the root `Report.pdf`. The 10 December audit version has 11 body
pages and a separate references page. It uses generated tables and findings from
the selected evidence, numbered GDPC equations, an original pipeline diagram,
relative-error tables and explicitly qualified scientific conclusions.

## Build

From the repository root:

```bash
python -m benchmarks.verify_evidence --output tmp/evidence-validation.json
python report/build_tables.py
tectonic report/main.tex --outdir tmp/report-build --keep-logs
```

Copy the rendered, visually reviewed `tmp/report-build/main.pdf` to `Report.pdf`.
The build uses IEEEtran, TikZ and Times New Roman via fontspec. Font installation
must be considered when building on another host. No Overleaf export is claimed.

## Selected evidence

`configs/report_evidence.json` owns the archive selection. The builder verifies
inputs and prediction-derived metrics before replacing report tables. It also
checks all 50 historical timing rows and their summary statistics. It fits no
models. `evidence.json` records selected paths, source/snapshot hashes, validation
scope and tracking receipts.

| Experiment | Selected measurement |
| --- | --- |
| 01 | Historical quality run with 28 main successes, 4 blocked Machine entries and 8 separate supplemental cases |
| 02 | Existing Colab batch `20261206T075218409055`, with 50 timings |
| 03 | Verified Colab artifact from finished W&B run `ysv6ckc4` |
| 04 | Verified Colab artifact from finished W&B run `fhwu0vjq` |

Experiments 03 and 04 include exact ordered NPZ inputs and all saved prediction
vectors. Their complete artifacts were downloaded and independently verified.
The original executed notebooks remain in
`results/colab/submitted_notebooks/20261210/`. Active notebooks now default to archive review and were executed end to end
in local Jupyter without credentials, external HTTP requests, or estimator fits.
Their outputs are review outputs. Original Colab measurements remain separately
preserved. Fresh cloud execution of the revised setup is not claimed.

## Limits

Machine is resolved by the documented core-scope exclusion in
`configs/reproduction_scope.json`. No further Machine run is required without an
original target mapping. The report covers 28/32 planned main cases, all 28
eligible cases, and seven of eight main datasets. Ecoli/Pendigits source definitions differ
from the paper, and original-author Pendigits/Letter runs timed out. The current
GDPC expansion loop has a cubic worst-case distance path. These limits are
stated in the report rather than hidden or replaced by invented results.

The team W&B project is private, confirmed through authenticated metadata.
Anonymous grader access is unavailable. Checked-in artifacts support review
without those credentials. See [the submission audit](../docs/SUBMISSION_AUDIT.md).
