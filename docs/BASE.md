# Hướng dẫn phát triển — TASK 01

## Trạng thái

Đã tạo bộ khung, giao diện chung, cấu hình, công cụ lưu kết quả, tích hợp W&B tùy chọn và kiểm thử nền tảng. Chưa tải dữ liệu, chưa triển khai thuật toán hay độ đo, chưa chạy thực nghiệm. Các phương thức TODO dùng `NotImplementedError` để không tạo kết quả giả. Notebook chỉ hiển thị kế hoạch và cấu hình cho tới khi chủ task hoàn thiện.

## Cài đặt

Khuyến nghị Python 3.11 hoặc 3.12. Chạy từ thư mục gốc.

Windows PowerShell (không cần kích hoạt môi trường):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m marimo edit notebooks/01_clustering_performance.py
```

Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -e . --no-deps
.venv/bin/python -m pytest -q
.venv/bin/python -m marimo edit notebooks/01_clustering_performance.py
```

Cài editable (`-e .`) để notebook nhận package `src` dù làm việc ở thư mục con. Cấu hình hiện đặt ngoài package; chạy từ bản checkout, không dùng wheel độc lập. `requirements.txt` dùng khoảng phiên bản; trước thực nghiệm chính thức, thống nhất môi trường và lưu `python -m pip freeze` (loại đường dẫn cục bộ/secret nếu có).

## Ranh giới công việc

- TASK 01: `configs/`, `src/config.py`, `src/contracts.py`, `src/utils.py`, `src/tracking.py`, `src/experiments.py`, cấu hình môi trường. Thay đổi hợp đồng chung cần thống nhất nhóm.
- TASK 02: `src/data.py`, `data/`, registry dữ liệu trong `configs/datasets.json`, kiểm thử tải và tiền xử lý.
- TASK 03: `src/gdpc.py`, `tests/test_gdpc.py`.
- TASK 04: `src/dpc.py`, `tests/test_dpc.py`.
- TASK 05: `src/kmeans.py`, `src/fcm.py`, `src/metrics.py`, `src/visualization.py`, kiểm thử tương ứng.
- TASK 06–09: mỗi task sở hữu notebook riêng, cấu hình thí nghiệm tương ứng, kết quả và hình.
- TASK 10: tích hợp, chạy lại tất cả, cập nhật README và liên kết, hoàn thiện báo cáo ở root.

## Hợp đồng giữa các thành phần

`load_dataset(name, **options)` trả `DatasetBundle(name, X, y, metadata)`. X là ma trận float hữu hạn (n_samples, n_features), y là vector nhãn thật hoặc None. Metadata ghi nguồn, tiền xử lý, seed, phiên bản và tình trạng xác minh. Không truyền y vào `fit`.

`BaseClusterer.fit(X)` trả self, thiết lập `result_ = ClusteringResult(labels, centers, metadata)`. `fit_predict(X)` trả vector nhãn nguyên, -1 là nhiễu. Không giả định số cụm bằng số lớp; `centers` (n_clusters, n_features) nếu có, metadata GDPC nên ghi center_indices, n_core_groups, n_boundary_groups. DPC/K-Means/FCM có thể sử dụng số cụm được cung cấp theo giao thức đối chứng đã ghi rõ; đó là thông tin bổ sung, không phải khả năng tự tìm số cụm.

`evaluate_clustering(y_true, y_pred)` trả dict có khóa `acc`, `ari`, `nmi`, `homogeneity`. TASK 05 phải thống nhất xử lý nhiễu, ánh xạ Hungarian với số cụm khác số lớp, không bỏ mẫu âm thầm. `relative_error` trả phần trăm hoặc None khi số gốc bằng 0.

`run_clustering(model, dataset)` đo thời gian riêng của `fit_predict`, sau đó đánh giá. Không tính tải dữ liệu, vẽ hình hoặc tải log vào thời gian thuật toán. TASK 07 phải ghi rõ có tính thao tác chọn tâm thủ công hay không; nên dùng quy tắc chọn tâm cố định để đo tự động và mô tả khác biệt với tác giả.

`tracking_run(name, config, mode=...)` mặc định disabled, không cần tài khoản. Dùng `offline` để thử lưu cục bộ, `online` sau khi đăng nhập `wandb login` và thiết lập project/entity. Không commit API key. Ví dụ:

```python
from src.tracking import tracking_run, log_metrics

with tracking_run("experiment-01-zoo", {"dataset": "zoo", "seed": 42}) as run:
    # Call the completed experiment here, then log measured metrics.
    pass
```

PowerShell: `$env:WANDB_MODE = "online"`; Bash: `export WANDB_MODE=online`. `.env.example` chỉ là ví dụ, không tự động nạp. Chọn chế độ công khai trên W&B và điền link thực sau khi chạy.

## Quy tắc thực nghiệm

`null` trong JSON là tham số chưa quyết định, không phải giá trị mặc định hợp lệ để chạy. Các dataset `blocked` cần xác minh trước khi tuyên bố tái hiện đúng. Không tự thay thế Machine/Pendigits, không điều chỉnh nhãn hoặc báo kết quả giả. Đọc `docs/assignment.md`, `paper/paper.pdf` và README.

## Git

Tạo nhánh riêng theo task, ví dụ `task/02-datasets`, `task/03-gdpc`, `task/04-dpc`. Giữ các file chung ổn định; thêm test cùng thay đổi. Có thể phát triển TASK 02–05 song song; TASK 06–09 viết notebook song song nhưng chỉ chạy đầy đủ khi các module cần thiết hoàn thành. Không commit môi trường ảo, dữ liệu lớn hoặc khóa truy cập.
