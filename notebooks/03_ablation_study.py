import marimo

__generated_with = '0.26.1'
app = marimo.App(width="full")


@app.cell
def _():
    import os
    from pathlib import Path
    import pandas as pd
    import marimo as mo
    from src.config import get_experiment_config
    from src.supplemental_experiments import run_supplemental
    return Path, get_experiment_config, mo, os, pd, run_supplemental


@app.cell
def _(get_experiment_config, mo):
    experiment_config = get_experiment_config("03")
    mo.md("""# Experiment 03 — Khảo sát tỷ lệ nhóm lõi

    Zoo và Two Moons: cùng X, dc, thứ tự và seed=42; chỉ thay core_ratio=0.3/0.5/0.7/0.9/1.0. Mốc so sánh là 0.7. Two Moons dùng 2.000 mẫu, noise=0.05, dc=0.1 như Experiment 02. Đây là lựa chọn nhóm; một seed không đủ kết luận độ ổn định thống kê.

    **Cách chạy:** mặc định chỉ hiển thị thiết kế; bảng bên dưới cho biết có kết quả hay chưa.
    Mở notebook mặc định chỉ hiện cấu hình. Để đọc kết quả đã có, đặt
    `GDPC_REUSE_ARCHIVE` đến thư mục đầu ra. Để chạy mới, đặt
    `GDPC_RUN_PENDING=1` và `GDPC_RESULTS_DIR` đến thư mục chưa tồn tại.
    """)
    return (experiment_config,)


@app.cell
def _(experiment_config, mo):
    mo.md(f"## 1. Thiết kế cố định trước khi đo\n\n`{experiment_config}`")
    return


@app.cell
def _(Path, mo, os, pd, run_supplemental):
    saved_archive = os.environ.get('GDPC_REUSE_ARCHIVE')
    execute = os.environ.get('GDPC_RUN_PENDING') == '1'
    if saved_archive:
        archive = Path(saved_archive)
        measured = pd.read_csv(archive / 'ablation_study.csv')
    elif execute:
        destination = os.environ.get('GDPC_RESULTS_DIR')
        if not destination:
            raise ValueError('Set GDPC_RESULTS_DIR to a new output directory before fitting.')
        archive = Path(destination)
        measured = run_supplemental('03', archive, os.environ.get('WANDB_MODE', 'disabled'))
    else:
        archive = None
        measured = None
    mo.md('## 2. Kết quả\n\nChưa chạy; chưa có điểm số hoặc hình đo thực tế.') if measured is None else mo.ui.table(measured, selection=None)
    return archive, measured


@app.cell
def _(archive, measured, mo):
    if measured is None:
        display = mo.md('## 3. Đầu ra khi chạy\n\nCSV, nhãn dự đoán, manifest cấu hình/môi trường/hash nguồn và biểu đồ được lưu riêng cho từng lượt. Lỗi được ghi rõ trong manifest; không ghi đè thư mục đã có.')
    else:
        images = [mo.image(str(path)) for path in sorted(archive.glob('*.png'))]
        display = mo.vstack(images + [mo.md('Đọc chất lượng cùng số cụm/noise và thời gian fit. Không chọn cấu hình thắng theo nhãn để thay giao thức đã khai báo.')])
    display
    return


if __name__ == "__main__":
    app.run()
