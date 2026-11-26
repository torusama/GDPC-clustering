import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from src.config import get_experiment_config
    return get_experiment_config, mo


@app.cell
def _(mo):
    mo.md("""# Thực nghiệm 3 – Khảo sát thành phần kỹ thuật

    **Trạng thái:** Khung notebook, chưa chạy thực nghiệm (TASK 08).

    Thay đổi tỷ lệ xác định nhóm lõi, giữ nguyên các điều kiện khác, đối chiếu với tỷ lệ 70%.
    """)
    return


@app.cell
def _(get_experiment_config, mo):
    experiment_config = get_experiment_config("03")
    mo.md(f"**Cấu hình dự kiến:** `{experiment_config}`")
    return (experiment_config,)


@app.cell
def _(mo):
    mo.md("""## 1. Chuẩn bị dữ liệu
    TODO: kiểm tra phiên bản, tải và tiền xử lý qua `src.data`.

    ## 2. Cài đặt và chạy thực nghiệm
    TODO: sử dụng các thuật toán trong `src`, ghi tham số và đo kết quả thực tế.

    ## 3. Đánh giá và trực quan hóa
    TODO: xuất số liệu, biểu đồ, đối chiếu và phân tích theo kế hoạch.

    ## 4. Theo dõi kết quả
    TODO: tích hợp W&B, điền liên kết công khai vào README sau khi hoàn thành.
    """)
    return


if __name__ == "__main__":
    app.run()
