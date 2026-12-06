import marimo

__generated_with = '0.26.1'
app = marimo.App(width='full')


# import the experiment tools and use a separate output directory for each run.
@app.cell
def _():
    import json
    import os
    import sys
    from pathlib import Path
    import pandas as pd
    import marimo as mo

    project_root = Path.cwd().resolve()
    if not (project_root / 'src').is_dir() and (project_root.parent / 'src').is_dir():
        project_root = project_root.parent
    if not (project_root / 'src').is_dir():
        raise FileNotFoundError('Run this notebook from the project checkout so the src package is available.')
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    from src.config import PROJECT_ROOT, get_experiment_config
    from src.experiment_workflows import run_experiment
    tracking_mode = os.environ.get('WANDB_MODE', 'disabled')
    output_dir = os.environ.get('GDPC_RESULTS_DIR')
    reuse_archive = os.environ.get('GDPC_REUSE_ARCHIVE')
    run_experiment_again = os.environ.get('GDPC_RUN_EXPERIMENT') == '1'
    return PROJECT_ROOT, Path, get_experiment_config, json, mo, output_dir, pd, reuse_archive, run_experiment, run_experiment_again, tracking_mode


# explain the objective and separate author settings from team choices.
@app.cell
def _(mo):
    mo.md(r'''
    # Experiment 01 — Tái hiện chất lượng phân cụm

    **Mục tiêu:** đối chiếu Bảng 6, Mục 4.1.2 của paper GDPC trên tám bộ dữ liệu:
    Zoo, New Thyroid, Ecoli, Machine, Hayes-Roth, Sobar-72, Segment, Pendigits.
    So sánh **GDPC, DPC, K-Means và FCM** bằng ARI, NMI, Homogeneity; bổ sung ACC.

    **Quy tắc:** mọi thuật toán nhận cùng ma trận X đã min–max; seed cố định 42.
    Nhãn thật dùng sau fit để đánh giá, đồng thời cung cấp số lớp cho baseline cần k.
    GDPC không nhận k. Không dò dc/seed theo nhãn, không thay dataset hoặc tạo nhãn giả.

    Paper chỉ cung cấp dc của GDPC. DPC dùng cùng dc, quy tắc root rồi gamma,
    min–max và cấu hình khởi tạo là **lựa chọn nhóm**, chưa xác nhận giống tác giả.
    Dataset chưa xác minh vẫn hiện trong bảng với trạng thái blocked và ô số liệu trống.
    ''')
    return


# display the fixed configuration before fitting any model.
@app.cell
def _(get_experiment_config, mo):
    config = get_experiment_config('01')
    mo.md(f'''## 1. Cấu hình

    `seed={config['random_state']}`, preprocessing=`{config['preprocessing']}`.
    K-Means: k-means++, n_init=10, max_iter=300, tol=1e-4.
    FCM: m=2, max_iter=300, tol=1e-5. GDPC: core_ratio=0.7.

    Một lần chạy cho mỗi tổ hợp dataset/thuật toán, phù hợp bảng chất lượng;
    thời gian fit là thông tin bổ sung, không thay thế thực nghiệm tốc độ.
    ''')
    return (config,)


# execute the shared workflow and keep failures visible in the result table.
@app.cell
def _(PROJECT_ROOT, Path, config, output_dir, pd, reuse_archive, run_experiment, run_experiment_again, tracking_mode):
    default_archive = PROJECT_ROOT / 'results/experiment01_review/task06-kaggle-20261204-final'
    if reuse_archive:
        selected_archive = Path(reuse_archive)
    elif run_experiment_again:
        selected_archive = None
    elif default_archive.is_dir():
        selected_archive = default_archive
    else:
        raise FileNotFoundError('Không tìm thấy kết quả Experiment 01 đã lưu. Đặt GDPC_REUSE_ARCHIVE hoặc GDPC_RUN_EXPERIMENT=1 để chạy mới.')

    if selected_archive is not None:
        results = pd.read_csv(selected_archive / 'clustering_performance.csv')
    else:
        results = run_experiment('01', allow_partial=True, mode=tracking_mode,
                                output_dir=output_dir, configuration=config)
    return results, selected_archive


# locate the immutable artifacts produced by this run.
@app.cell
def _(Path, json, pd, results, selected_archive):
    run_id = results['run_id'].iloc[0]
    from src.config import RESULTS_DIR
    import os as run_os
    run_output = Path(run_os.environ.get('GDPC_RESULTS_DIR') or RESULTS_DIR / 'experiment01' / run_id)
    if selected_archive is not None:
        archive = selected_archive
        manifest = json.loads((archive / 'manifest.json').read_text(encoding='utf-8'))
    else:
        manifest = json.loads((run_output / 'manifests' / f'{run_id}.json').read_text(encoding='utf-8'))
        archive = run_output / 'runs' / run_id
    comparison = pd.read_csv(archive / 'clustering_comparison.csv')
    table6 = pd.read_csv(archive / 'table6_comparison.csv')
    audit = pd.read_csv(archive / 'dataset_audit.csv')
    analysis = (archive / 'analysis.md').read_text(encoding='utf-8')
    author_comparison = pd.read_csv(archive / 'author_comparison.csv')
    return analysis, archive, audit, author_comparison, comparison, manifest, run_id, table6


# show dataset provenance and explain the unresolved mismatches.
@app.cell
def _(audit, mo):
    mo.vstack([mo.md('''## 2. Kiểm tra dữ liệu

    Mỗi dòng có shape paper, shape quan sát, nguồn và fingerprint.
    Shape trong registry của dataset bị chặn chỉ là bằng chứng kiểm tra trước,
    không phải đã tải thành công trong lượt chạy này.
    '''), mo.ui.table(audit, selection=None)])
    return


# explain the dataset investigation and the meaning of each reproduction branch.
@app.cell
def _(mo):
    mo.md('''### Điều tra dữ liệu và tiền xử lý

    - **Ecoli:** 336×7, giữ đủ tám lớp; bỏ Sequence Name. Chưa biết vì sao paper ghi tám chiều.
    - **Segment:** gộp 210 train và 2.100 test, giữ mọi mẫu trùng. Cột hằng bằng 9 được bỏ ở bản 18 chiều; bản 19 chiều giữ lại để kiểm tra độ nhạy.
    - **Pendigits:** đủ 10.992 mẫu, 16 đặc trưng, 10 lớp. Khác thông số paper nên chỉ đối chiếu tham khảo.
    - **Letter:** đủ 20.000×16, 26 lớp; nhánh giả thuyết riêng với dc=.15, không đổi tên thành Pendigits.
    - **Machine:** tám khoảng PRP được UCI liệt kê đã được kiểm tra ở bảng phụ;
      paper chưa xác nhận quy tắc đó, nên bảng chính vẫn giữ trạng thái blocked.

    Nguồn verified không đồng nghĩa preprocessing khớp tác giả. Mỗi file có SHA-256,
    partition, thứ tự, cột giữ/bỏ và fingerprint. Quyết định tiền xử lý dựa trên
    schema/thuộc tính dữ liệu trước khi xem điểm số. Nhãn thật không đi vào fit.
    ''')
    return


# display measured metrics alongside cluster and noise counts.
@app.cell
def _(mo, results):
    successful_count = int((results['status'] == 'success').sum())
    blocked_count = int((results['status'] == 'blocked').sum())
    error_count = int((results['status'] == 'error').sum())
    mo.vstack([mo.md(f'''## 3. Kết quả chạy

    **{successful_count} thành công / {blocked_count} bị chặn / {error_count} lỗi**.
    Xem `n_clusters`, `n_noise` cùng độ đo. Không bỏ điểm nhiễu khỏi đánh giá.
    ACC ghép nhãn Hungarian; điểm -1 tính sai. ARI/NMI/Homogeneity giữ mọi mẫu.
    '''), mo.ui.table(results, selection=None)])
    return


# present the paper scores, reproduced scores and relative errors together.
@app.cell
def _(comparison, mo, table6):
    mo.vstack([mo.md(r'''## 4. Đối chiếu Bảng 6

    Bảng rộng đặt số paper và số chạy lại cạnh nhau. Bảng chi tiết có lý do thiếu tham chiếu.
    Sai lệch tương đối: $100 |r-p| / |p|$. Nếu $p=0$, để trống tỷ lệ và giữ sai lệch tuyệt đối.
    **ACC không có tham chiếu trong paper.** NMI Ecoli/FCM in `054486` bị đánh dấu mơ hồ,
    không tự điền dấu thập phân. Blocked không có điểm số hoặc sai lệch giả.
    '''), mo.ui.table(table6, selection=None), mo.ui.table(comparison, selection=None)])
    return


# distinguish published scores from execution of the author's unchanged functions.
@app.cell
def _(author_comparison, mo):
    mo.vstack([mo.md('''## 5. Đối chiếu mã nguồn tác giả

    Ba nguồn được ghi riêng: số Bảng 6, chạy code tác giả, implementation nhóm.
    Code gốc được pin commit và chạy trong interpreter riêng với perpy 0.1.14.
    Adapter chỉ thay phần nhập file tương tác bằng X đã xác minh; không sửa thuật toán.
    Đây là **hàm gốc có adapter I/O**, không phải hardcoded main chạy nguyên trạng.
    Lượt bổ sung dùng giới hạn riêng: Segment/Segment19 1 giờ, Pendigits 4 giờ,
    Letter 8 giờ. Log giai đoạn, CPU và RAM mỗi 30 giây được lưu riêng từng dataset.
    Giới hạn 90 giây trước đó không đủ để kết luận code không chạy được.
    Trên Kaggle, Pendigits và Letter đã hết giới hạn 4/8 giờ khi chạy code tác giả;
    hai kết quả nhóm vẫn có sẵn. Không coi timeout là kết quả chất lượng bằng 0.

    perpy 0.1.14 có `load(..., scaling=True)` dùng MinMaxScaler, `dist` là Euclid;
    ARI/NMI/Homogeneity gọi sklearn. ACC gốc trực tiếp khác ACC Hungarian của nhóm.
    Khác biệt grouping/core/boundary đã ghi ở báo cáo điều tra, nhưng chưa có thí nghiệm
    cô lập để quy toàn bộ sai lệch metric cho từng bước thuật toán.
    Sentinel dương của code gốc được giữ nguyên trong kết quả; đổi sentinel sang -1
    chỉ là kiểm tra độ nhạy đánh giá riêng, không thay thế nhãn tác giả.
    Đặt `GDPC_REUSE_ARCHIVE` để xem lại artifacts mà không fit lại thuật toán nhóm.
    '''), mo.ui.table(author_comparison, selection=None)])
    return


# display figures created from this run's real measurements.
@app.cell
def _(archive, mo):
    mo.vstack([mo.md('## 6. Trực quan hóa'),
               mo.image(str(archive / 'figures' / 'quality_comparison.png')),
               mo.image(str(archive / 'figures' / 'paper_comparison.png'))])
    return


# explain observed differences without asserting untested causal explanations.
@app.cell
def _(analysis, mo):
    mo.vstack([mo.md('''### Cách đọc phân tích bên dưới

    Bảng Letter so sánh tham khảo với hàng Pendigits của paper vì paper không có
    hàng Letter; đó không phải sai lệch tái hiện cùng dataset. Báo cáo Machine
    giả thuyết được trình bày riêng ở mục 8.
    '''), mo.md(analysis)])
    return


# provide a concrete local handoff and distinguish offline tracking from publishing.
@app.cell
def _(PROJECT_ROOT, archive, manifest, mo, run_id):
    try:
        archive_label = archive.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        archive_label = archive.name
    mo.md(f'''## 7. Tái lập và bàn giao

    Run ID: `{run_id}`. Thư mục artifacts: `{archive_label}`.
    Tracking: `{manifest['tracking_mode']}`. Lưu CSV, hình, phân tích, nhãn dự đoán,
    tâm, metadata, fingerprint dữ liệu và hash source code/config.

    Mặc định notebook đọc review đã lưu để xem kết quả mà không fit lại.
    Đặt `GDPC_RUN_EXPERIMENT=1` để chạy lại, hoặc `GDPC_REUSE_ARCHIVE` để chọn archive.
    Lượt chạy mới tạo thư mục riêng trong `results/experiment01/` nếu không chỉ định output.
    Đặt `WANDB_MODE=offline` để ghi W&B cục bộ. Online cần tài khoản và project;
    Molab dùng bản xem trước public từ GitHub; Run All được kiểm tra riêng trước khi liên kết.
    Xem `docs/EXPERIMENT01.md` để biết lệnh chạy và điều kiện hoàn tất còn lại.
    ''')
    return


# read the separately measured Machine hypothesis without replacing the main row.
@app.cell
def _(mo, pd):
    from src.config import PROJECT_ROOT as _machine_project_root
    _machine_path = _machine_project_root / 'results/machine_reconstruction/prp-uci-ranges-20261204/results.csv'
    if _machine_path.exists():
        _machine_rows = pd.read_csv(_machine_path)
        _machine_display = mo.vstack([mo.md('''## 8. Machine: giả thuyết từ tám khoảng PRP của UCI

        `machine.names` công bố tám khoảng PRP với số mẫu 31/121/27/13/7/4/2/4.
        Nhánh 7d dùng sáu đặc trưng phần cứng + ERP, nhánh 6d bỏ ERP; cả hai bỏ PRP khỏi X.
        Đây là nhãn suy ra theo khoảng nguồn, **chưa xác nhận là nhãn paper**.
        Kết quả hàm tác giả chưa khớp Bảng 6; hàng Machine chính vẫn chưa xác minh.
        Không chọn lại dc/seed/ngưỡng theo metric. Xem `docs/MACHINE_RECONSTRUCTION.md`.
        '''), mo.ui.table(_machine_rows, selection=None)])
    else:
        _machine_display = mo.md('Chưa có archive kiểm chứng giả thuyết Machine PRP; xem docs/MACHINE_RECONSTRUCTION.md.')
    _machine_display
    return


if __name__ == '__main__':
    app.run()
