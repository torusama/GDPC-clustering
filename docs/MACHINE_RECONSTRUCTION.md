# Machine label analysis

Experiment 01 keeps Machine blocked because the paper does not provide its eight-class labels or construction rule. UCI's Computer Hardware dataset is a regression dataset; its `machine.names` file lists eight PRP ranges. Those ranges form a reproducible hypothesis, not verified paper labels.

The ranges and counts in the raw data are:

| Inferred class | PRP range | Samples |
| ---: | --- | ---: |
| 0 | 0–20 | 31 |
| 1 | 21–100 | 121 |
| 2 | 101–200 | 27 |
| 3 | 201–300 | 13 |
| 4 | 301–400 | 7 |
| 5 | 401–500 | 4 |
| 6 | 501–600 | 2 |
| 7 | Above 600 | 4 |

The hypothesis was evaluated with six hardware features and with those features plus ERP. PRP was excluded from both feature matrices. ERP is related to PRP, so it may introduce leakage; neither schema is confirmed as the paper's preprocessing.

For the 7-feature hypothesis, GDPC achieved ARI 0.239292, NMI 0.312410, and homogeneity 0.221551 under the recorded team protocol. The authors' function produced ARI 0.127517, NMI 0.213973, and homogeneity 0.133237. These metrics use inferred labels and cannot verify the paper's reported scores.

The separate archives preserve inputs, labels, predictions, and hashes: [local reconstruction](../results/machine_reconstruction/prp-uci-ranges-20261204/) and [Kaggle validation](../results/kaggle/downloads/machine-prp-20261205-v1/). The main Experiment 01 table remains blocked pending a verified target-label definition.
