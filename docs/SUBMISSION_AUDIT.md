# Project audit — 10 December 2026

The project has verified experimental evidence, but final public submission is
not yet complete. This audit applies the team's updated instruction to use
separate Jupyter notebooks on Colab. The supplied assignment copy still specifies
Marimo/Molab, so that platform substitution is explicitly disclosed.

## Experiment verification

| Experiment | Evidence checked | Finding |
| --- | --- | --- |
| 01 | 36 saved successful prediction sets, fingerprints, four metrics and paper reference deviations | 28 main successes and 8 separate supplemental successes. Four Machine rows remain blocked. This is a historical quality measurement, not a new Colab rerun. |
| 02 | 50 Colab fit timings, complete 5-size x 2-method x 5-repeat grid, means and sample standard deviations | Timing summaries match. Per-fit prediction vectors were not archived, so external quality cannot be independently recomputed for this historical batch. |
| 03 | Finished W&B run `ysv6ckc4`, complete artifact, 10 settings, exact NPZ inputs and prediction labels | All metrics, paired inputs, settings, group counts and reference differences pass independent verification. |
| 04 | Finished W&B run `fhwu0vjq`, complete artifact, 4 methods, Iris 150 x 4 inputs and prediction labels | All metrics and feature-only cutoff checks pass. GDPC returns 4 clusters and 8 noise points. This measured outcome must remain visible. |

Verification receipts are in `results/colab/20261210_download_receipt.json`,
`report/evidence.json` and the report's saved validation snapshot. The authoritative
selection is `configs/report_evidence.json`. Original executed notebooks and W&B
source snapshots are retained. English wording and cell-comment edits do not
constitute a new measurement.

## Assignment coverage and corrections

| Requirement | Assessment |
| --- | --- |
| Main performance comparison plus a second important experiment | Table 6 quality comparison and Figure 9 timing design are present. Full Table 6 reproduction remains scientifically incomplete. |
| At least three appropriate metrics | ACC with Hungarian matching, ARI, NMI and Homogeneity are implemented and checked. |
| Self-designed ablation | Ten core-ratio cases on Zoo and Two Moons. Fixed data, dc and seed, with 70% reference. |
| New dataset | Iris is evaluated on all four scaled features. PCA is used only after fitting. |
| Author-code comparison | Seven successful author comparisons are retained. Pendigits and Letter author runs timed out. No unmeasured results are substituted. |
| Relative deviations | CSV deviations exist and are now also presented in a complete report table. Undefined and ambiguous references stay blank. |
| Method, notation and pipeline | Added numbered GDPC equations, an original flowchart and an explicit core-selection monotonicity explanation. |
| Critical analysis | Replaced reporting practices with three qualified method strengths, plus limits, assumptions and future directions. |
| IEEE report, 10–15 body pages and at least six references | Rebuilt report has 11 body pages plus a separate references page with ten entries. The original root PDF had only four pages. All pages were rendered for review. |
| README submission index | Added member responsibilities, direct notebook/Colab/W&B mapping, report/paper links and setup/verification commands. |
| Clean notebook presentation | Active notebooks 01–04 use English visible text and error messages, no semicolons in source, and one concise comment describing each code cell. Numerical outputs and image bytes are preserved. |

## Scientific and implementation limits

- Machine is resolved by a documented exclusion from labeled main reproduction.
  Its original eight-class mapping was not recovered. The source-based PRP
  investigation is complete, but remains a separate hypothesis. No further
  Machine run is required under the core scope. Coverage is 28/32 original main
  cases and 7/8 datasets. See `configs/reproduction_scope.json`.
- Ecoli's official seven numeric features differ from the paper's eight. Official
  Pendigits has 10,992 samples and ten classes instead of the paper's 20,000/26.
  Letter remains a separately named hypothesis. Segment's constant-feature
  removal and 19-feature sensitivity branch remain disclosed.
- The GDPC restart-after-assignment implementation has a cubic worst-case
  distance path. A disconnected duplicate-group probe performs 330, 2660 and
  21320 pair comparisons for 20, 40 and 80 samples. The report now states this
  accurately. The completed Colab measurements retain their original algorithm
  source. No unmeasured optimized runtime is claimed.
- Experiment 03 and Iris use one seed and a single fit per case. Their timing
  differences do not establish statistically reliable speed rankings.

## Remaining submission actions

1. The team W&B project is private, confirmed by authenticated project metadata.
   Anonymous access remains unavailable. Selected artifacts are checked in so
   a grader can inspect inputs, labels, metrics and figures without team credentials.
2. Hosted links use `main`. Check the published source, notebooks and report against the selected evidence.
3. Machine is closed by the explicit core-scope exclusion. Missing target labels
   are not replaced by invented results. Member responsibilities are in the README.
4. All four active notebooks passed default archive Run All in local Jupyter,
   with HTTP requests and estimator fitting blocked. Review outputs are saved
   in the active notebooks. Original 03/04 Colab execution outputs are preserved
   separately. No new cloud measurement of the revised setup is claimed.

The core-scope assignment permits a partial reproduction with justified limits.
Completing the public handoff does not establish the missing Machine label rule
or turn author-code timeouts into successful reference results.

Review used direct source inspection and executable checks. GitNexus did not
have an index for this repository, so no graph-based coverage is claimed.

## Final Machine handling and cleanup

The Machine investigation is closed by an explicit core-scope exclusion, with a
fresh primary-source check and validated alternative results. The paper's
classification target is not reconstructed. This is a recorded limitation of the
selected scope rather than an outstanding request to execute another notebook.
See `results/machine_reconstruction/scope_decision_20261210/decision.json`.

The cleanup removed 17,052 temporary files (356,807,603 bytes), including scratch
virtual environments, fixture exports, browser research profiles, stale Marimo
session caches and superseded one-time preparation scripts. The deletion log is
`results/colab/maintenance/cleanup_20261210.json`. Active source, tests, original
paper, root `.env`, measured inputs/predictions, W&B artifacts and original executed
notebooks were retained. Historical import/export adapters remain only where
existing reproducibility checks still reference them. Pinned author source and
the perpy package required by those compatibility checks remain in the ignored
research cache.

## Prospective GitHub package

The packaging review removes three superseded Experiment 01 directories from
the next-commit index while retaining all local files. The selected evidence and
all sources/tests remain publishable. An isolated copy of the prospective file
set passes 244 tests, selected-evidence verification and report-table generation
without a private `.env` or developer data cache. See
[the packaging checklist](GITHUB_PACKAGING.md) and
`results/colab/github_package_validation.json`.
