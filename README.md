# GDPC — Density Peak Clustering

Đồ án Khai thác dữ liệu: tự cài đặt và tái hiện phương pháp [A Fast Density Peak Clustering Method with Autoselect Cluster Centers](https://doi.org/10.1155/2022/4176101), so sánh với DPC, K-Means và Fuzzy C-Means.

## Thành viên

| Họ và tên | MSSV |
| --- | --- |
| Võ Tấn An | 24127318 |
| Trịnh Tấn Phát | 24127485 |

## Bắt đầu

Khuyến nghị Python 3.11 hoặc 3.12. Chạy từ thư mục gốc:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m pytest -q
marimo edit notebooks/01_clustering_performance.py
```

Hướng dẫn Windows, chạy batch và tracking: [docs/getting-started.md](docs/getting-started.md).

## Thực nghiệm

| Nội dung | Notebook | Trạng thái |
| --- | --- | --- |
| Chất lượng phân cụm — Bảng 6 | [01](notebooks/01_clustering_performance.py) | [28 lượt chính + 8 bổ sung thành công; Machine blocked; W&B offline](docs/EXPERIMENT01.md) |
| Tốc độ xử lý — Hình 9 | [02](notebooks/02_runtime_comparison.py) | Đã chạy cục bộ |
| Khảo sát tỷ lệ nhóm lõi | [03](notebooks/03_ablation_study.py) | [10 cấu hình thành công trên Kaggle CPU](docs/EXPERIMENT03_04.md) |
| Đánh giá trên Iris | [04](notebooks/04_new_dataset.py) | [4 thuật toán thành công trên Kaggle CPU](docs/EXPERIMENT03_04.md) |

Outputs mới chưa được push hoặc đồng bộ W&B. Xem [chỉ mục thực nghiệm](docs/experiments.md) và [kết quả, giới hạn](docs/EXPERIMENT_RESULTS.md) trước khi sử dụng số liệu.

| Notebook | Molab | W&B |
| --- | --- | --- |
| [01 — Clustering performance](notebooks/01_clustering_performance.py) | [Preview theo link người dùng cung cấp](https://molab.marimo.io/github/torusama/GDPC-clustering/blob/feat/runtime-comparison-experiment-workflow-enhancements/notebooks/01_clustering_performance.py) — HTTP 200; chưa kiểm tra outputs mới sau push | Offline; chờ entity/project chung để sync |
| [02 — Runtime](notebooks/02_runtime_comparison.py) | Chưa xác minh | Chưa xác minh URL công khai |
| [03 — Ablation](notebooks/03_ablation_study.py) | Session đã xuất; chưa xuất bản | Offline `5ub62p5j` |
| [04 — Iris](notebooks/04_new_dataset.py) | Session đã xuất; chưa xuất bản | Offline `zp51lbrv` |

Điều tra dữ liệu và code tác giả cho Task 06: [TASK06_INVESTIGATION.md](docs/TASK06_INVESTIGATION.md). Session/output notebook 01 được chuẩn bị cục bộ; chưa commit, push hoặc đồng bộ W&B lên mạng.

Để xem lại Experiment 01, mở notebook 01 rồi Run All; notebook mặc định đọc kết quả đã lưu. Hướng dẫn chạy lại và [đăng nhập, điền project W&B để sync sau](docs/EXPERIMENT01.md#chuẩn-bị-wb-để-điền-sau) có trong tài liệu bàn giao.

Review code tác giả: **7 dataset đã thành công**; Pendigits/Letter hết budget 4/8 giờ trên Kaggle CPU, chưa có metric tác giả. Machine chưa xác minh nhãn paper. [Báo cáo Experiment 01 hiện hành](results/experiment01_review/task06-kaggle-20261204-final/report.html) giữ 36 lượt nhóm đã đo, kèm bảng ba nguồn và phụ lục Machine. [Bằng chứng Kaggle](docs/KAGGLE_RUNS.md); [trạng thái job](results/kaggle/launch_status.json).

Machine đã có [nhánh tái dựng từ tám khoảng PRP của UCI](docs/MACHINE_RECONSTRUCTION.md): 10 lượt kiểm chứng 7d/6d với nhãn, prediction và metric thật. Nhánh này chưa khớp kết quả paper, nên hàng tái hiện chính xác tiếp tục chưa xác minh.

## Tài liệu và đầu ra

- [Chỉ mục tài liệu](docs/README.md): kiến trúc, dữ liệu, kế hoạch và giao thức thực nghiệm.
- [Kết quả](results/) và [biểu đồ](figures/).
- [Báo cáo](Report.pdf) — bản thảo; [nguồn Overleaf](https://www.overleaf.com/project/6b0da780ff8a4b1352dc8a17/share#4755ab0e81b04cdc22ebf0c1d9d35403916aaccaa1d1f393).
- [Bài báo gốc](paper/paper.pdf) và [yêu cầu đồ án](docs/assignment.md).
