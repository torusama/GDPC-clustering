# Historical Implementation Baseline

This note records the initial smoke check from 30 November 2026, not the current project status. It used CPython 3.12.16 and reported 11 passing checks in `tests/test_base.py`.

At that point, DPC still raised `NotImplementedError` and could not be used in comparisons. The dependency was resolved: `src/dpc.py` now implements the baseline used by the experiment workflows. DPC no longer raises that placeholder error during the comparison workflow, and selected 01/02 evidence includes DPC rows. See the [DPC implementation note](DPC.md), [Experiment 01](EXPERIMENT01.md), and [Experiment 02](EXPERIMENT02.md).

The historical smoke result is not a current full-suite test claim. No test suite was run as part of the current report and Colab update.
