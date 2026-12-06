# Cài đặt và chạy

Khuyến nghị Python 3.11 hoặc 3.12. Chạy từ root repository. Dependency Python ở `requirements.txt`; cấu hình dữ liệu và thực nghiệm ở `configs/`. Bản freeze của môi trường đã chạy nằm tại [results/environment-freeze.txt](../results/environment-freeze.txt).

## Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m pytest -q
```

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m marimo edit notebooks/01_clustering_performance.py
```

## Notebook

Trong môi trường đã kích hoạt, mở notebook tương ứng rồi chạy Run All:

```bash
marimo edit notebooks/01_clustering_performance.py
marimo edit notebooks/02_runtime_comparison.py
```

Experiments 03/04 have validated saved archives. Current evidence and publication status for all four experiments are maintained in [experiments.md](experiments.md).

## Batch và tracking

Ví dụ chạy một phần Experiment 01 khi có dataset chưa xác minh:

```python
from src.experiment_workflows import run_experiment

results = run_experiment("01", allow_partial=True)
# Experiment 02: run_experiment("02")
```

Tracking mặc định disabled, không cần tài khoản. Dùng `mode="offline"` để lưu W&B cục bộ, hoặc `mode="online"` sau khi có tài khoản/project và đăng nhập bằng `wandb login`. Notebook đọc biến môi trường `WANDB_MODE`; `GDPC_RESULTS_DIR` cho phép chuyển đầu ra sang thư mục riêng. Không commit khóa API.

Đầu ra gồm CSV trong `results/`, provenance trong `results/manifests/` và hình trong `figures/`. Dòng bị chặn/lỗi giữ trạng thái và lý do, không có kết quả số giả. Xem [giao thức](experimental_protocol.md), [nguồn dữ liệu](../data/README.md) và [bàn giao](HANDOFF.md) trước khi chạy kết quả chính thức.

Hướng dẫn phát triển và API dùng chung: [BASE.md](BASE.md). Việc chạy mã nguồn Python không yêu cầu cài công cụ build LaTeX; báo cáo được build trên Overleaf.
