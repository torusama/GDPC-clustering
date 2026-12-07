# Project Plan and Work Allocation

This plan reflects the current work split and delivery state. The [official assignment checklist](assignment.md) is authoritative for grading requirements; the [handoff](HANDOFF.md) records selected evidence and remaining external work.

| Work package | Owner | Status | Evidence |
| --- | --- | --- | --- |
| Shared architecture, configuration, tracking, and result contracts | An, with team integration | Implemented | `src/config.py`, `src/contracts.py`, `src/tracking.py`, `src/experiments.py` |
| Data loading, preprocessing, and provenance | Phát | Implemented; dataset deviations documented | `src/data.py`, `data/README.md`, Experiment 01 archive |
| GDPC | Phát | Implemented from the paper with documented interpretation choices | `src/gdpc.py`, report method section |
| DPC | An | Implemented; comparison dependency resolved | `src/dpc.py`, [DPC note](DPC.md) |
| K-Means, FCM, metrics, visualization, and experiment integration | Phát and An | Implemented | `src/`, selected experiment archives |
| Experiments 01–02 | Phát | Selected evidence validated and published | [Experiment index](experiments.md), W&B archive runs |
| Experiments 03–04 | An | Selected evidence validated, published, and displayed in Colab | [Experiments 03/04](EXPERIMENT03_04.md) |
| English IEEE report | Phát | Source audited and local preview rebuilt; final Overleaf PDF review is pending | Ignored `report/` source and evidence index |

## Reproduction scope

- Experiment 01 compares the main quality matrix with Table 6. It has 28 successful records, four blocked Machine entries, and eight supplemental records for Segment-19 and Letter.
- Experiment 02 records five paired timing repeats at five Two Moons sizes. GDPC is faster in the selected environment but collapses to one cluster at 4,000 and 10,000 samples.
- Experiment 03 varies GDPC `core_ratio` from 0.3 to 1.0 on Zoo and Two Moons. Each configuration uses one seed.
- Experiment 04 evaluates GDPC, DPC, K-Means, and FCM on Iris. GDPC does not receive `k`; the baselines receive the known class count.

## Dataset decisions

The paper's reported Machine labels remain unverified; that row stays blocked. UCI Ecoli and Pendigits have shapes different from the paper's descriptions. Segment-18 is the main branch, with Segment-19 and Letter kept separate as supplemental checks. See [Experiment 01](EXPERIMENT01.md), [data sources](../data/README.md), and [Machine reconstruction](MACHINE_RECONSTRUCTION.md).

## Delivery

The four native Colab notebooks and selected public W&B archive runs are linked in the root [README](../README.md). Phát will upload the LaTeX source to Overleaf. The local PDF preview meets the 10–15 content-page range; review the final Overleaf export after it is available.
