# Machine Dataset: PRP-Range Hypothesis

## Conclusion

UCI's `machine.names` lists eight PRP intervals with sample counts matching the published histogram. Those intervals support a separate, reproducible Machine hypothesis branch. The GDPC paper does not confirm that it used these ranges as class labels, and the original author function does not match Table 6 under this hypothesis. This is hypothesis validation, not recovery of the paper's target labels or preprocessing.

Evidence and rerun files are under `results/machine_reconstruction/prp-uci-ranges-20261204/`; the Kaggle cross-check is under `results/kaggle/downloads/machine-prp-20261205-v1/`. See the [machine reconstruction job](https://www.kaggle.com/code/vtan2405/gdpc-machine-prp-20261205-run) and its [validation record](../results/kaggle/downloads/machine-prp-20261205-v1/validation.json).

## What the paper reports

- Section 4.1.2 cites reference [23] for Machine.
- Table 5 reports 209 instances, seven dimensions, and eight clusters, but gives no label vector or class-construction rule.
- Table 6 reports `dc=0.106`, ARI `0.50151`, NMI `0.53098`, and homogeneity `0.42842` for GDPC.
- The data availability section points generally to UCI. The [authors' repository](https://github.com/yongbiaoLi/GDPC) contains code and synthetic data, but its main script reads a local directory and uses the final column as a label; it does not identify a Machine-specific target.

The [UCI Computer Hardware dataset](https://archive.ics.uci.edu/dataset/29/computer+hardware) is a regression dataset. Its `machine.names` file calls PRP continuous and provides this eight-interval histogram:

| Inferred label | PRP interval | UCI count | Raw-file count |
| ---: | --- | ---: | ---: |
| 0 | 0–20 | 31 | 31 |
| 1 | 21–100 | 121 | 121 |
| 2 | 101–200 | 27 | 27 |
| 3 | 201–300 | 13 | 13 |
| 4 | 301–400 | 7 | 7 |
| 5 | 401–500 | 4 | 4 |
| 6 | 501–600 | 2 | 2 |
| 7 | Above 600 | 4 | 4 |

This published regression histogram does not prove that UCI provides an eight-class classification task or that the paper used these intervals as labels. The hypothesis uses a source-defined partition instead of thresholds selected to improve clustering scores.

## Evaluated feature schemas

1. **7d:** `MYCT, MMIN, MMAX, CACH, CHMIN, CHMAX, ERP`; labels are inferred from PRP ranges. Vendor, model, and PRP are excluded from `X`. ERP is estimated performance related to PRP, so leakage and equivalence to the paper's preprocessing remain unresolved.
2. **6d:** the six hardware features only, with the same labels, row order, and min–max preprocessing. This is a schema sensitivity check; the branch was not selected by score.

Both schemas were evaluated with team GDPC, DPC, K-Means, and FCM, plus the original GDPC functions. The configuration used `dc=0.106`, `core_ratio=0.7`, and seed 42. Baselines received `k=8`; GDPC did not. The raw source SHA-256 is `c95f0e52fb8381a14a24aa7e9f4b50f72a08639ecfd8cc619ab779919dbd448b`. The archive records the raw data, `machine.names`, inferred labels, normalized inputs, predictions, and source hashes.

## 7d results

| Implementation | ACC | ARI | NMI | Homogeneity | Clusters / noise |
| --- | ---: | ---: | ---: | ---: | ---: |
| Authors' GDPC function | 0.631579 | 0.127517 | 0.213973 | 0.133237 | 6 / 0 |
| Team GDPC | 0.617225 | 0.239292 | 0.312410 | 0.221551 | 6 / 15 |
| Team DPC | 0.339713 | -0.009389 | 0.243201 | 0.254412 | 8 / 0 |
| Team K-Means | 0.569378 | 0.337661 | 0.482232 | 0.502967 | 8 / 0 |
| Team FCM | 0.425837 | 0.220005 | 0.422348 | 0.502463 | 8 / 0 |

These metrics use the inferred PRP partition, not verified paper ground truth. The original function's positive noise sentinel is preserved and evaluated as a cluster; `noise=0` counts only labels equal to `-1`. Its ARI, NMI, and homogeneity differ from Table 6 by 0.373993, 0.317007, and 0.295183, respectively. This mismatch neither proves that the PRP hypothesis is wrong nor confirms that the paper used it; the paper's processed data and environment remain unknown.

In the selected run, team GDPC and the authors' GDPC function receive the same scores on the 6d and 7d branches; other baselines change. The archive also records Silhouette, Davies–Bouldin, and Calinski–Harabasz. Those unlabeled metrics omit `-1` points and record their coverage, so they must be read with the noise count. They do not verify the inferred labels or replace the paper's external metrics.

The main Experiment 01 table therefore keeps Machine blocked and its metric cells blank. To verify the paper's actual setup, a source file with row order and labels, or an author-provided label, feature, and normalization rule, is still required.
