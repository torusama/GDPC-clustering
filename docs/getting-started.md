# Cài đặt và chạy

Cấu hình dữ liệu và thực nghiệm nằm trong `configs/`. Môi trường đã chạy được ghi tại [results/environment-freeze.txt](../results/environment-freeze.txt).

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
```

## Google Colab

Mở notebook 01/02 từ [chỉ mục notebooks](../notebooks/README.md) rồi chọn **Run all**. Mặc định chúng đọc archive đã lưu, không fit lại và không cần W&B credentials. Thực nghiệm 02 mới nhất chạy bằng Colab CLI; archive và môi trường được ghi tại [docs/EXPERIMENT02.md](EXPERIMENT02.md). Notebook 03/04 sẽ được chuyển sang Colab trong change bàn giao tiếp theo.

## Batch và tracking

Ví dụ chạy một phần Experiment 01 khi có dataset chưa xác minh:

```python
from src.experiment_workflows import run_experiment

results = run_experiment("01", allow_partial=True)
# Experiment 02: run_experiment("02")
```

Tracking mặc định disabled, không cần tài khoản. Dùng `mode="offline"` để lưu W&B cục bộ, hoặc `mode="online"` sau khi có tài khoản/project và đăng nhập bằng `wandb login`. Notebook đọc biến môi trường `WANDB_MODE`; `GDPC_RESULTS_DIR` cho phép chuyển đầu ra sang thư mục riêng. Không commit khóa API.

Đầu ra gồm CSV, provenance và hình trong archive được chọn. Dòng bị chặn/lỗi giữ trạng thái và lý do, không có kết quả số giả. Xem [giao thức](experimental_protocol.md), [nguồn dữ liệu](../data/README.md) và [bàn giao](HANDOFF.md) trước khi chạy kết quả chính thức.

Hướng dẫn phát triển và API dùng chung: [BASE.md](BASE.md). Việc chạy mã nguồn Python không yêu cầu cài công cụ build LaTeX; báo cáo được build trên Overleaf.
