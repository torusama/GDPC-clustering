# Task 06: Timeout Review and Error Analysis

This document consolidates the historical author-code runtime investigation. Its original 90-second timeout notes were superseded by longer Kaggle CPU jobs. The selected evidence and current job provenance are linked from [Experiment 01](EXPERIMENT01.md), [Kaggle run records](KAGGLE_RUNS.md), and [remaining work](REMAINING_WORK.md).

## Runtime budgets and interpretation

| Dataset | Later author-code budget | Rationale recorded at the time |
| --- | ---: | --- |
| Segment / Segment-19 | 1 hour | Table 7 reports about 1,046 seconds for Segment; hardware and source may differ. |
| Pendigits | 4 hours | Table 7 reports about 3,596 seconds; the UCI representation and hardware differ. |
| Letter | 8 hours | Separate 20,000-row branch with a conservative operational budget. |

These were operating limits, not predicted runtimes or a same-hardware speed comparison. The author-code Pendigits and Letter jobs reached their allocated limits. No partial metric is treated as a result. The selected team archives remain valid and separate.

Historical process logs sampled stage, wall time, CPU time, process-tree RSS, and available RAM. RSS samples are not peak-memory measurements. The full pairwise distance matrix was not allocated for the rowwise DPC path, and no memory peak is inferred from a theoretical matrix size.

## Machine label evidence

The UCI Computer Hardware raw file has 209 rows, six hardware attributes, PRP, and ERP; it does not provide a verified eight-class label column. UCI lists eight PRP intervals with counts matching its histogram, which supports the supplemental 6d/7d hypothesis in [Machine reconstruction](MACHINE_RECONSTRUCTION.md). The paper does not confirm that partition, so the main Machine row remains blocked.

## Verified observations and hypotheses

Directly observed differences include source shape/partition, Segment's constant feature, `perpy` Min–Max behavior, the original output sentinel, and code-path differences in grouping and boundary assignment. They do not by themselves quantify how much each difference changes a score.

A saved-label-only sensitivity check remapped the author's positive sentinel to `-1` without rerunning a model. ACC changed by -0.027907 for Thyroid, -0.002976 for Ecoli, and -0.263889 for Sobar-72; it was unchanged for Zoo and Hayes-Roth. ARI, NMI, and homogeneity changed by at most approximately `1.11e-16`, because renaming a cluster does not change its partition. Thus sentinel renaming alone does not explain the observed differences in those three metrics. Original labels and metrics remain preserved.

Input order, core merging, boundary propagation, fallback indexing, initialization, and library versions remain possible causes where no isolating experiment was performed. The team did not tune its implementation to force scores toward the paper.
