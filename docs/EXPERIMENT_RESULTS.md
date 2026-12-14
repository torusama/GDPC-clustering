# Selected experiment results

`configs/report_evidence.json` is the authoritative selection. All four active notebooks review saved evidence by default. Original executed 03/04 notebooks are preserved in `results/colab/submitted_notebooks/20261210/`.

| Experiment | Selected archive / run | Observations |
| --- | --- | --- |
| 01 | `results/experiment01_review/task06-kaggle-20261204-final/` | 28 successful eligible main cases, four excluded Machine entries and eight separate supplemental cases. |
| 02 | `results/experiment02_colab/20261206T075218409055/` | 50 timings. GDPC has lower mean fit time at all five sizes but returns one cluster at 4,000 and 10,000 samples, with zero ARI/NMI. |
| 03 | `results/colab/experiment03/experiment-03-20261210T111721147512Z-complete-v0/` / `ysv6ckc4` | Ten configurations measured on Colab on 10 December. Zoo ARI rises from 0.761255 to 0.852476 at r=0.7; Two Moons rises from 0.504633 to 0.998000. Both plateau through r=1.0 in these runs. |
| 04 | `results/colab/experiment04/experiment-04-20261210T111838668847Z-complete-v0/` / `fhwu0vjq` | Four Colab fits on 10 December. GDPC has ARI 0.525422, four clusters and eight noise points; FCM has the highest measured ARI, 0.728747. |

03/04 record Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3 and scikit-learn 1.6.1. Saved exact NPZ inputs and prediction labels permit independent metric verification without regenerating data. Older Kaggle 03/04 archives are historical and are not the selected timings or figures.

## Interpretation limits

- Machine is excluded by the [core-scope decision](MACHINE_RECONSTRUCTION.md). Coverage is 28/32 planned main cases, all 28 eligible cases, and seven of eight datasets.
- Ecoli and Pendigits differ from the paper's source shapes. Segment-19 and Letter are separate supplemental branches; they do not replace main datasets.
- Pendigits/Letter author-code runs timed out within their recorded budgets. Missing reference scores remain unavailable.
- 03/04 each use one seed. Baselines receive known k while GDPC chooses its cluster count. A plateau on two datasets does not establish a universal core ratio.
- GDPC's speed advantage in Experiment 02 must be read with its quality loss. The current implementation has a cubic worst-case distance path.

## Tracking access

Selected W&B links are in the [notebook index](../notebooks/README.md). The repeated anonymous check on 14 December verified the project and all four selected finished runs, including configurations, metrics and downloadable files. Checked-in artifacts remain inspectable without team credentials. The receipt is `results/maintenance/20261214/public-access.json`; no visibility change or new fit was performed.
