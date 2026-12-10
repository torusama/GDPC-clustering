import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")


# load the saved benchmark by default and keep fresh runs opt-in.
@app.cell
def _():
    import json
    import os
    from pathlib import Path
    import sys

    import marimo as mo
    import pandas as pd

    project_root = Path.cwd().resolve()
    if not (project_root / "src").is_dir() and (project_root.parent / "src").is_dir():
        project_root = project_root.parent
    if not (project_root / "src").is_dir():
        raise FileNotFoundError("Run this notebook from the project checkout so the src package is available.")
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    from src.config import PROJECT_ROOT, get_experiment_config
    from src.experiment_workflows import run_experiment

    config = get_experiment_config("02")
    reuse_archive = os.environ.get("GDPC_REUSE_ARCHIVE")
    run_again = os.environ.get("GDPC_RUN_EXPERIMENT") == "1"
    output_dir = os.environ.get("GDPC_RESULTS_DIR")
    tracking_mode = os.environ.get("WANDB_MODE", "disabled")
    return (
        PROJECT_ROOT,
        Path,
        config,
        json,
        mo,
        output_dir,
        pd,
        reuse_archive,
        run_again,
        run_experiment,
        tracking_mode,
    )


# describe the measured protocol and its limits before showing results.
@app.cell
def _(config, mo):
    mo.md(f"""
    # Experiment 02 — Runtime comparison

    So sánh GDPC/DPC trên Two Moons ở {', '.join(map(str, config['sample_sizes']))} mẫu.
    Giao thức trong `docs/experimental_protocol.md`: seed 42, noise 0.05, shuffle,
    min–max, một warm-up và năm lần đo. GDPC dùng `core_ratio=0.7`; DPC dùng `dc=0.1`
    và hai cụm. Đây là lựa chọn nhóm; Hình 9 không có bảng thời gian chính xác.

    **Mặc định chỉ đọc archive đã lưu**, không chạy fit mới và không cần W&B login.
    Để chạy lại, đặt `GDPC_RUN_EXPERIMENT=1` cùng `GDPC_RESULTS_DIR` trỏ đến thư mục mới.
    """)
    return


# select an immutable archive or explicitly run a new batch in a fresh directory.
@app.cell
def _(PROJECT_ROOT, Path, config, json, output_dir, pd, reuse_archive, run_again, run_experiment, tracking_mode):
    if run_again:
        if not output_dir:
            raise ValueError("Set GDPC_RESULTS_DIR to a new output directory before fitting.")
        selected_archive = Path(output_dir)
        if selected_archive.exists() and any(selected_archive.iterdir()):
            raise FileExistsError("GDPC_RESULTS_DIR must be new or empty; existing evidence will not be overwritten.")
        selected_archive.mkdir(parents=True, exist_ok=True)
        results = run_experiment(
            "02",
            allow_partial=True,
            mode=tracking_mode,
            output_dir=selected_archive,
            configuration=config,
        )
        run_id = str(results["run_id"].iloc[0])
        manifest_path = selected_archive / "manifests" / f"{run_id}.json"
    else:
        selected_archive = (
            Path(reuse_archive)
            if reuse_archive
            else PROJECT_ROOT / "results/experiment02_colab/20261206T075218409055"
        )
        runs_path = selected_archive / "runtime_runs.csv"
        summary_path = selected_archive / "runtime_comparison.csv"
        if not runs_path.is_file() or not summary_path.is_file():
            raise FileNotFoundError(
                f"Runtime archive is incomplete at {selected_archive}; "
                "set GDPC_REUSE_ARCHIVE to a valid archive or enable a fresh run explicitly."
            )
        results = pd.read_csv(runs_path)
        run_ids = results["run_id"].dropna().astype(str).unique().tolist()
        if len(run_ids) != 1:
            raise ValueError(f"Expected one immutable run in the selected archive, found {run_ids}.")
        run_id = run_ids[0]
        manifest_path = selected_archive / "manifests" / f"{run_id}.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Missing run manifest: {manifest_path}")

    summary = pd.read_csv(selected_archive / "runtime_comparison.csv")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if str(manifest.get("run_id")) != run_id or manifest.get("experiment_id") != "02":
        raise ValueError("The runtime archive manifest does not match the selected experiment run.")
    if "status" in results and not set(results["status"].dropna()).issubset({"success", "blocked", "error"}):
        raise ValueError("The runtime archive contains unknown run statuses.")
    return manifest, results, run_id, selected_archive, summary


# show the runtime aggregates and per-run quality records together.
@app.cell
def _(PROJECT_ROOT, manifest, mo, results, run_id, selected_archive, summary):
    successful = int((results["status"] == "success").sum())
    complete_groups = int(summary["complete"].fillna(False).astype(bool).sum())
    try:
        archive_label = selected_archive.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        archive_label = selected_archive.name
    mo.vstack([
        mo.md(f"""
        ## Kết quả đã lưu

        Run `{run_id}` · tracking `{manifest.get('tracking_mode', 'unknown')}` ·
        {successful}/{len(results)} lần đo thành công · {complete_groups}/{len(summary)} nhóm đủ năm lần.
        Archive: `{archive_label}`. Thời gian chỉ gồm `fit`; tải dữ liệu, đánh giá,
        vẽ và tracking nằm ngoài timer.
        """),
        mo.ui.table(summary, selection=None),
        mo.md("### Từng lần đo và chất lượng phân cụm"),
        mo.ui.table(results, selection=None),
    ])
    return


# display the saved runtime figure without refitting or recreating measurements.
@app.cell
def _(PROJECT_ROOT, Path, mo, selected_archive):
    figure_path = selected_archive / "figures" / "runtime_comparison.png"
    if not figure_path.is_file():
        figure_path = PROJECT_ROOT / "figures" / "runtime_comparison.png"
    if figure_path.is_file():
        mo.image(str(figure_path))
    else:
        mo.md("Chưa có biểu đồ runtime trong archive đã chọn.")
    return


# state the observed quality and explain the comparison boundary.
@app.cell
def _(mo, summary):
    mo.md("""
    ## Diễn giải

    Đọc runtime cùng ARI/NMI và số cụm: GDPC có thể chạy nhanh nhưng suy giảm chất lượng
    nếu gộp Two Moons thành một cụm. Các lựa chọn preprocessing và quy tắc tâm DPC là
    giao thức của nhóm, không được khẳng định là tham số gốc của tác giả. Figure 9 chỉ
    được đối chiếu định tính vì paper không công bố số liệu thanh chính xác.

    Archive mặc định là phép đo lịch sử; không xem lại notebook sẽ tự chạy batch mới.
    W&B online chỉ được liên kết sau khi đã xác minh quyền xem công khai của project.
    """)
    return


if __name__ == "__main__":
    app.run()
