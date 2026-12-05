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
| Chất lượng phân cụm — Bảng 6 | [01](notebooks/01_clustering_performance.py) | Đã chạy một phần; một số dataset cần xác minh |
| Tốc độ xử lý — Hình 9 | [02](notebooks/02_runtime_comparison.py) | Đã chạy cục bộ và ghi W&B online |
| Khảo sát tỷ lệ nhóm lõi | [03](notebooks/03_ablation_study.py) | Chưa hoàn tất |
| Đánh giá trên Iris | [04](notebooks/04_new_dataset.py) | Chưa hoàn tất |

W&B đã nhận run 01/02; Molab chưa được kiểm tra Run All hosted. Xem [chỉ mục thực nghiệm](docs/experiments.md) và [kết quả, giới hạn](docs/EXPERIMENT_RESULTS.md) trước khi sử dụng số liệu.

## Tài liệu và đầu ra

- [Chỉ mục tài liệu](docs/README.md): kiến trúc, dữ liệu, kế hoạch và giao thức thực nghiệm.
- [Kết quả](results/) và [biểu đồ](figures/).
- [Báo cáo](Report.pdf) — bản thảo; [nguồn Overleaf](https://www.overleaf.com/project/6b0da780ff8a4b1352dc8a17/share#4755ab0e81b04cdc22ebf0c1d9d35403916aaccaa1d1f393).
- [Bài báo gốc](paper/paper.pdf) và [yêu cầu đồ án](docs/assignment.md).
