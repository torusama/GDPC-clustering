# Experiment 03/04 — Kết quả Kaggle CPU, 04/12/2026

**Current selection — 10 December 2026:** the report now uses the completed Colab
runs [03](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/ysv6ckc4)
and [04](https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/fhwu0vjq).
Their complete artifacts were downloaded. All 14 configurations, exact input
fingerprints, prediction labels and external metrics passed independent validation.
See `configs/report_evidence.json`, `report/evidence.json` and
[the submission audit](SUBMISSION_AUDIT.md). The older Kaggle figures and timings
below are historical evidence and are not the selected supplemental measurements.
Active notebook wording and comments are now English. The original executed
notebooks remain separately archived, with measured values and images preserved.

Đã hoàn tất 10 cấu hình ablation và 4 thuật toán trên Iris. Chạy bằng snapshot working tree, seed 42, min–max; giữ nguyên thuật toán nhóm. Đã tải đủ CSV, nhãn, hình, manifest, source snapshot, session/HTML Marimo và W&B offline. Kiểm tra lại toàn bộ metric từ nhãn đã lưu, số cụm/noise và hash nguồn/dữ liệu đều đạt; xem [validation](../results/kaggle/validation_supplemental.json).

Notebook 03/04 đã có bản Jupyter/Colab `.ipynb`; xem cách chạy ở cuối tài liệu. Kết quả Kaggle dưới đây vẫn được giữ nguyên.

Môi trường đo: Kaggle CPU, 4 CPU logic, RAM 33.658.155.008 bytes (khoảng 31,35 GiB), Python 3.13.18; NumPy 2.2.1, SciPy 1.17.1, sklearn 1.8.0. BLAS/OpenMP một thread. Runtime là một phép đo fit cho mỗi cấu hình; không diễn giải chênh lệch nhỏ như benchmark tốc độ hoặc gộp với runtime Windows.

## Experiment 03 — Độ nhạy core_ratio

[Job Kaggle](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-03) · [CSV](../results/kaggle/downloads/03-v1/results/experiment/ablation_study.csv) · [HTML từ Kaggle](../results/kaggle/downloads/03-v1/results/report.html) · [HTML trình bày cập nhật](../results/kaggle/reports/03.html) · [Manifest](../results/kaggle/downloads/03-v1/results/experiment/manifest.json).

Giữ nguyên X/dc/thứ tự cho năm tỷ lệ; Zoo dc=0.718, Two Moons 2.000 mẫu/noise=0.05/dc=0.1. Mốc đã khai báo trước là 0.7.

| Dataset | core_ratio | ARI | Số cụm | Noise | Nhóm lõi / biên |
| --- | --- | --- | --- | --- | --- |
| Zoo | 0.3 | 0.761255 | 4 | 18 | 6 / 48 |
| Zoo | 0.5 | 0.778664 | 4 | 17 | 11 / 43 |
| Zoo | 0.7 | 0.852476 | 7 | 6 | 20 / 34 |
| Zoo | 0.9 | 0.852476 | 7 | 6 | 20 / 34 |
| Zoo | 1.0 | 0.852476 | 7 | 6 | 20 / 34 |
| Two Moons | 0.3 | 0.504633 | 4 | 0 | 8 / 20 |
| Two Moons | 0.5 | 0.885707 | 3 | 0 | 13 / 15 |
| Two Moons | 0.7 | 0.998000 | 2 | 0 | 19 / 9 |
| Two Moons | 0.9 | 0.998000 | 2 | 0 | 25 / 3 |
| Two Moons | 1.0 | 0.998000 | 2 | 0 | 25 / 3 |

![Hình 1. Chất lượng và số nhóm/cụm/noise khi thay core_ratio; đường đứng đánh dấu mốc 0.7.](../results/kaggle/downloads/03-v1/results/experiment/ablation_study.png)

Trong các điều kiện này, giảm tỷ lệ xuống 0.3/0.5 làm ít nhóm trở thành lõi và giảm ARI. Tăng từ 0.7 đến 0.9/1.0 không tăng các metric chất lượng: Zoo có cùng ngưỡng mật độ bằng 1 do mật độ rời rạc; Two Moons đổi số nhóm lõi nhưng vẫn cho cùng điểm đánh giá. Quan sát này cho thấy số nhóm lõi và chất lượng phân cụm cuối có thể không thay đổi cùng nhau. Không đủ cơ sở kết luận 0.7 tối ưu cho mọi dữ liệu; đây là hai dataset và một seed. CSV chứa cả ACC/NMI/Homogeneity và sai lệch so với mốc, không chỉ ARI.

Two Moons sinh trên Linux có sai khác số học tối đa `2.220446049250313e-16` với snapshot Windows; nhãn thật trùng hoàn toàn. Fingerprint Linux và Windows được ghi riêng. Năm tỷ lệ trong lượt này dùng cùng ma trận Linux, nên so sánh cặp trong ablation không trộn hai ma trận.

W&B offline run: `5ub62p5j`; chưa đồng bộ lên project công khai.

## Experiment 04 — Iris

[Job Kaggle](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-04) · [CSV](../results/kaggle/downloads/04-v1/results/experiment/new_dataset.csv) · [HTML từ Kaggle](../results/kaggle/downloads/04-v1/results/report.html) · [HTML trình bày cập nhật](../results/kaggle/reports/04.html) · [Manifest](../results/kaggle/downloads/04-v1/results/experiment/manifest.json).

Phân cụm trên 150×4 đặc trưng đã min–max. Quy tắc dc cố định trước đánh giá là phân vị 2% khoảng cách Euclid dương: `dc=0.09868857211314684`. GDPC không nhận k; DPC/K-Means/FCM biết k=3 theo giao thức baseline. PCA chỉ dùng vẽ.

| Thuật toán | ACC | ARI | NMI | Homogeneity | Cụm / noise |
| --- | --- | --- | --- | --- | --- |
| GDPC | 0.666667 | 0.525422 | 0.622609 | 0.598004 | 4 / 8 |
| DPC | 0.853333 | 0.663434 | 0.754001 | 0.731080 | 3 / 0 |
| K-Means | 0.886667 | 0.716342 | 0.741912 | 0.736419 | 3 / 0 |
| FCM | 0.893333 | 0.728747 | 0.743311 | 0.740412 | 3 / 0 |

![Hình 2. Bốn metric chất lượng trên Iris với giao thức nhóm.](../results/kaggle/downloads/04-v1/results/experiment/new_dataset_comparison.png)

![Hình 3. PCA để quan sát kết quả phân cụm sau khi fit trên cả bốn đặc trưng; nhãn thật chỉ dùng đánh giá.](../results/kaggle/downloads/04-v1/results/experiment/iris_pca.png)

GDPC có điểm thấp hơn các baseline trong lượt này, tạo bốn cụm và tám điểm noise; quy tắc chọn dc không dùng nhãn chưa bảo đảm khôi phục ba loài Iris. Baseline có thêm thông tin k nên không coi đây là so sánh hoàn toàn ngang điều kiện. Không đổi dc theo điểm sau khi đo để làm đẹp kết quả. PCA có thể che cấu trúc ở các chiều bị bỏ khi vẽ; không dùng hình chiếu làm bằng chứng duy nhất về chất lượng. W&B offline run: `zp51lbrv`; chưa đồng bộ lên project công khai.

## Review or measure again

Open [03](../notebooks/03_ablation_study.ipynb) or
[04](../notebooks/04_new_dataset.ipynb). Both default to archive review of the
selected **Colab** artifacts. No W&B key, external dataset download or fitting
is required. This never loads the older Kaggle measurements shown above.

Set `RUN_MODE = "run"` in the first cell to measure again on a Colab CPU runtime.
Choose disabled/offline tracking, or online tracking with credentials for your
own writable entity. Each measurement creates a new output directory. Online
runs upload complete validated evidence in the final cell. That cell may be
retried independently after an upload failure.

All four current archive paths passed local Jupyter execution with HTTP and
estimator fitting blocked. Original executed Colab 03/04 notebooks remain
separately archived. This local review receipt does not certify a new cloud run.
See the [notebook guide](../notebooks/README.md).
