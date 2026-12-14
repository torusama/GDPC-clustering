# Experiment 01: dataset audit

The selected archive is [task06-kaggle-20261204-final](../results/experiment01_review/task06-kaggle-20261204-final/). It contains 28 eligible main fits, four excluded Machine entries and eight supplemental Segment-19/Letter fits. Saved labels and all four metrics are independently validated.

| Dataset | Observed representation | Comparison boundary |
| --- | --- | --- |
| Zoo | 101 × 16, seven classes | Matches reported shape |
| New Thyroid | 215 × 5, three classes | Matches reported shape |
| Ecoli | 336 × 7, eight classes | Paper reports eight features |
| Machine | 209 rows, no verified eight-class target | Excluded from labeled main evaluation |
| Hayes–Roth | 132 × 4, three classes | Training partition; identifier removed |
| Sobar-72 | 72 × 19, two classes | Matches reported shape |
| Segment | 2,310 × 18, seven classes | Combined partitions; constant feature removed |
| Pendigits | 10,992 × 16, ten classes | Paper reports 20,000 samples and 26 classes |
| Segment-19 | 2,310 × 19, seven classes | Supplemental constant-feature sensitivity |
| Letter | 20,000 × 16, 26 classes | Supplemental identity hypothesis; never renamed Pendigits |

A shape match does not establish identical preprocessing. All methods receive the same matrix within each comparison. Seven author-code dataset comparisons completed; Pendigits and Letter reached their runtime budgets. The raw FCM/Ecoli NMI reference is ambiguous and remains unavailable. Timeouts and missing references are not replaced with zero scores.

See the [protocol](experimental_protocol.md), [Machine decision](MACHINE_RECONSTRUCTION.md), [source registry](../configs/datasets.json) and [selected results](EXPERIMENT_RESULTS.md).
