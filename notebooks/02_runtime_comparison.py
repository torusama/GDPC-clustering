import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import os
    tracking_mode = os.environ.get("WANDB_MODE", "disabled")
    output_dir = os.environ.get("GDPC_RESULTS_DIR")
    from src.experiment_workflows import run_experiment
    from src.config import get_experiment_config

    return get_experiment_config, mo, run_experiment, tracking_mode, output_dir


@app.cell
def _(mo):
    mo.md("""
    # Runtime comparison

    Giao thức trong `docs/experimental_protocol.md`. Seed 42; các lựa chọn nhóm được phân biệt với tham số tác giả. Nhãn thật chỉ dùng sau fit. Các dòng blocked không có số liệu giả.

    ## Chuẩn bị và chạy

    Notebook chạy batch cục bộ với tracking disabled. Xem bảng trạng thái trước khi kết luận đã tái hiện đầy đủ.
    """)


@app.cell
def _(get_experiment_config):
    config = get_experiment_config("02")
    return (config,)


@app.cell
def _(run_experiment, config, tracking_mode, output_dir):
    results = run_experiment("02", allow_partial=True, mode=tracking_mode, output_dir=output_dir, configuration=config)
    return (results,)


@app.cell
def _(mo, results):
    mo.ui.table(results)


@app.cell
def _(mo):
    mo.md("""
    ## Diễn giải

    Đối chiếu metric cùng số cụm và nhiễu. Preprocessing và quy tắc tâm DPC là lựa chọn nhóm, có thể gây sai lệch. Dataset chưa khớp nguồn được ghi blocked. Runtime được đo riêng fit; Figure 9 chỉ được đối chiếu định tính khi thiếu số liệu chính xác.

    ## Theo dõi

    Kết quả CSV và manifest lưu trong results/. Chọn offline/online qua workflow khi cần; chỉ công bố link Molab/W&B sau khi đã kiểm tra thực tế.
    """)


if __name__ == "__main__":
    app.run()
