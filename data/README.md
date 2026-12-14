# Dataset sources

`configs/datasets.json` and `src/data.py` record source URLs, partitions, feature/target rules and expected shapes. Loaders cache raw files with SHA-256 checks and processed matrices with metadata fingerprints. Corrupted caches, missing values and nonfinite features are rejected. Sample order and duplicates are preserved; min–max scaling is a team choice where the authors' preprocessing is unknown.

| Dataset | Selected source / representation |
| --- | --- |
| Zoo | UCI, 101 × 16; animal-name identifier removed |
| New Thyroid | UCI new-thyroid.data, 215 × 5; first column is target |
| Hayes–Roth | UCI training partition, 132 × 4; ID removed |
| Sobar-72 | UCI archive CSV, 72 × 19 |
| Ecoli | UCI, 336 × 7; sequence identifier removed; paper reports eight features |
| Segment | UCI train/test combined, 2,310 × 18; constant region-pixel-count removed |
| Pendigits | UCI train/test combined, 10,992 × 16 and ten classes; paper reports 20,000/26 |
| Segment-19 / Letter | Separately named supplemental branches; not replacements for main datasets |
| Machine | UCI regression source; excluded from labeled main evaluation without verified targets |
| Iris | scikit-learn bundled data, 150 × 4; source recorded in metadata |
| Two Moons | Generated inputs with sample count, noise, seed and shuffle recorded |

Raw caches are local under `data/raw/`; processed caches are under `data/processed/`. Selected measured inputs are preserved separately under the paths in `configs/report_evidence.json`, including exact NPZ snapshots for Colab Experiments 03/04. Each manifest records the original source files, source hashes, ordered feature columns, target definition, preprocessing and full dataset fingerprint. These records provide the exact version identity beyond nominal dataset names.

A matching shape does not prove equivalence to the paper's data. See the [quality dataset audit](../docs/EXPERIMENT01.md) and [Machine scope decision](../docs/MACHINE_RECONSTRUCTION.md).
