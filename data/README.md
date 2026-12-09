# Dataset sources and preparation

Raw input files are downloaded from their public sources when a fresh data-loading workflow runs. Raw and processed dataset files are not committed; the selected result archives contain predictions, metrics, figures, manifests, and source/data fingerprints. The Colab notebooks read those saved archives by default.

## Primary datasets

| Dataset | Observed or paper shape | Source and preparation notes |
| --- | --- | --- |
| Zoo | 101 samples, 16 features, 7 classes | [UCI Zoo](https://archive.ics.uci.edu/dataset/111/zoo). Remove the animal-name identifier; retain the original class label. |
| New Thyroid | 215 samples, 5 features, 3 classes | [UCI Thyroid Disease](https://archive.ics.uci.edu/dataset/102/thyroid+disease). Use the New Thyroid partition and retain source order. |
| Ecoli | 336 samples, 7 numeric features, 8 classes | [UCI Ecoli](https://archive.ics.uci.edu/dataset/39/ecoli). Exclude the sequence identifier; the observed feature count differs from the paper's reported representation. |
| Machine | 209 samples; the paper reports 7 features and 8 classes | [UCI Computer Hardware](https://archive.ics.uci.edu/dataset/29/computer+hardware). The paper's eight-class label mapping is unverified, so the main comparison remains blocked. |
| Hayes–Roth | 132 samples, 4 features, 3 classes | [UCI Hayes–Roth](https://archive.ics.uci.edu/dataset/44/hayes+roth). The selected archive uses the documented training partition. |
| Sobar-72 | 72 samples, 19 features, 2 classes | [UCI Cervical Cancer Behavior Risk](https://archive.ics.uci.edu/dataset/537/cervical+cancer+behavior+risk). |
| Segment | 2,310 samples, 18 features, 7 classes | [UCI Image Segmentation](https://archive.ics.uci.edu/dataset/50/image+segmentation). Combine the 210-row training and 2,100-row test partitions; exclude the constant feature for the paper-shape branch. |
| Pendigits | 10,992 samples, 16 features, 10 classes | [UCI Pen-Based Recognition of Handwritten Digits](https://doi.org/10.24432/C5MG6K). This differs from the paper's stated 20,000 samples and 26 classes; do not rename another dataset to fill the gap. |
| Iris | 150 samples, 4 features, 3 classes | [UCI Iris](https://archive.ics.uci.edu/dataset/53/iris), loaded from the scikit-learn bundled copy; the manifest records this source choice. |

## Synthetic and supplemental datasets

| Dataset | Generation or source | Use |
| --- | --- | --- |
| Two Moons | [scikit-learn `make_moons`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html), noise 0.05, random state 42, shuffled | Experiment 02 uses 2,000–10,000 samples; Experiment 03 uses 2,000. |
| Segment-19 | UCI Image Segmentation with the constant feature retained | Supplemental sensitivity branch; not a replacement for the 18-feature Segment comparison. |
| Letter Recognition | [UCI Letter Recognition](https://archive.ics.uci.edu/dataset/59/letter+recognition), 20,000 samples, 16 features, 26 classes | Separate hypothesis check; not Pendigits and not a paper result. |

## Provenance and limitations

The dataset registry is [configs/datasets.json](../configs/datasets.json). Experiment manifests record source URLs, source-file SHA-256 hashes, partitions, row order, selected columns, preprocessing, shape, and dataset fingerprints. Copies of the manifests accompany the selected results under `results/`.

The loader preserves source order and duplicate records, excludes identifiers and target columns from features, rejects missing/non-finite values, and records any explicit feature selection. Min–max scaling is a documented team choice where the paper leaves preprocessing unspecified. Matching dimensions alone do not establish that a dataset partition or preprocessing choice is identical to the authors' setup.
