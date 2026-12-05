"""Build a standalone local report from an already measured Experiment 01 run."""

import argparse
import base64
import html
import json
from pathlib import Path
import shutil

import pandas as pd


# render archived evidence without rerunning or changing any clustering result.
def main():
    """Write report.html containing results, author comparison, plots and source.

    The input is a completed archive directory with measured CSVs. This report
    is a local presentation of those artifacts, not a new experiment run.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--machine-review', type=Path,
                        help='Attach a completed supplemental Machine hypothesis without changing the main table.')
    args = parser.parse_args()
    archive = args.archive
    if args.machine_review:
        machine_manifest = json.loads((args.machine_review/'manifest.json').read_text(encoding='utf-8'))
        if machine_manifest.get('status') != 'complete' or machine_manifest.get('paper_label_rule_verified') is not False:
            raise ValueError('Expected a completed, explicitly unconfirmed Machine hypothesis.')
        destination = archive/'machine_hypothesis'
        if destination.exists():
            # Rendering can be repeated, but a different snapshot must never
            # replace the Machine evidence already attached to this review.
            for path in args.machine_review.rglob('*'):
                if path.is_file() and (not (destination/path.relative_to(args.machine_review)).is_file()
                                       or path.read_bytes() != (destination/path.relative_to(args.machine_review)).read_bytes()):
                    raise FileExistsError('A different Machine review is already attached.')
        else:
            shutil.copytree(args.machine_review, destination)
    summary = json.loads((archive/'summary.json').read_text(encoding='utf-8'))
    sections = [f'<h1>Experiment 01 — Chất lượng phân cụm</h1><p>Run {html.escape(summary["run_id"])}</p>',
                f'<p><strong>{summary["successful"]} lượt thành công, {summary["blocked"]} lượt bị chặn, {summary["errors"]} lỗi.</strong></p>',
                '<p>Kết quả paper, code tác giả và implementation nhóm được phân biệt. '
                'Đối chiếu tham khảo khi chưa xác nhận toàn bộ dữ liệu/preprocessing. '
                'Letter là giả thuyết riêng; Machine chưa có nhãn tám lớp đã xác minh.</p>']
    for title, filename in [('Dữ liệu và provenance','dataset_audit.csv'),
                            ('Kết quả chính','main_results.csv'),
                            ('Nhánh độ nhạy và giả thuyết','supplemental_results.csv'),
                            ('Paper và kết quả nhóm','table6_comparison.csv'),
                            ('Ba nguồn: paper, code tác giả, nhóm','author_comparison.csv')]:
        frame = pd.read_csv(archive/filename)
        if filename == 'dataset_audit.csv':
            frame = frame[['dataset','status','paper_match_status','paper_n_samples',
                           'observed_n_samples','paper_n_features','observed_n_features',
                           'paper_n_classes','observed_n_classes']]
        elif filename in ('main_results.csv','supplemental_results.csv'):
            frame = frame[['dataset','algorithm','status','acc','ari','nmi','homogeneity',
                           'n_clusters','n_noise','runtime_seconds','paper_match_status']]
        sections.append(f'<h2>{html.escape(title)}</h2><div class="table">' +
                        frame.to_html(index=False, na_rep='—', float_format='{:.6f}'.format)+'</div>')
    for name, caption in [('quality_comparison.png','Hình 1. Điểm đo thật trên các bộ đủ điều kiện; không đổi blocked thành 0.'),
                          ('paper_comparison.png','Hình 2. Điểm paper và điểm chạy lại; đường chéo biểu thị bằng nhau.')]:
        encoded = base64.b64encode((archive/'figures'/name).read_bytes()).decode('ascii')
        sections.append(f'<figure><img src="data:image/png;base64,{encoded}"><figcaption>{caption}</figcaption></figure>')
    analysis = (archive/'analysis.md').read_text(encoding='utf-8')
    sections.append('<h2>Phân tích và giới hạn</h2><pre>'+html.escape(analysis)+'</pre>')
    if (archive/'review_analysis.md').exists():
        review = (archive/'review_analysis.md').read_text(encoding='utf-8')
        sections.append('<h2>Review: bằng chứng và giả thuyết</h2><pre>'+html.escape(review)+'</pre>')
    if (archive/'discrepancy_audit.csv').exists():
        audit = pd.read_csv(archive/'discrepancy_audit.csv')
        sections.append('<h2>Độ nhạy của cách đánh giá sentinel</h2><div class="table">'+audit.to_html(index=False,na_rep='—',float_format='{:.6f}'.format)+'</div>')
    if (archive/'machine_hypothesis/results.csv').exists():
        machine = pd.read_csv(archive/'machine_hypothesis/results.csv')
        sections.append('<h2>Machine: kiểm chứng riêng tám khoảng PRP từ UCI</h2>'
                        '<p><strong>Chưa xác nhận là nhãn của paper.</strong> '
                        'UCI machine.names công bố tám khoảng PRP với số mẫu 31/121/27/13/7/4/2/4. '
                        'Nhánh 7d dùng sáu thuộc tính phần cứng cộng ERP; nhánh 6d bỏ ERP. '
                        'Cả hai loại PRP và ID khỏi X. ERP là hiệu năng ước lượng liên quan PRP, '
                        'nên schema 7d chưa được xác minh là giao thức của paper. '
                        'Các điểm bên dưới đánh giá partition suy ra theo khoảng nguồn, '
                        'không thay các ô Machine còn thiếu trong bảng chính.</p>'
                        '<p>Hàm GDPC tác giả trên nhánh 7d cho ARI 0.12752; paper ghi 0.50151. '
                        'Giả thuyết đã chạy được nhưng chưa tái hiện điểm Bảng 6. '
                        '<a href="machine_hypothesis/report.html">Xem nguồn nhãn, kết quả nội tại và giới hạn</a>.</p>')
        columns = ['dimensions', 'algorithm', 'acc', 'ari', 'nmi', 'homogeneity', 'n_clusters', 'n_noise']
        sections.append('<div class="table">'+machine[columns].to_html(
            index=False, na_rep='—', float_format='{:.6f}'.format)+'</div>')
    source = Path('notebooks/01_clustering_performance.py').read_text(encoding='utf-8')
    sections.append('<details><summary>Mã notebook Marimo</summary><pre>'+html.escape(source)+'</pre></details>')
    style = '''body{font:16px/1.6 system-ui,sans-serif;background:#fff;color:#172033;margin:32px auto;max-width:1400px;padding:0 24px}
    h1,h2{color:#16385b}h2{margin-top:42px}.table{overflow:auto;border:1px solid #dbe3ec;border-radius:8px}
    table{border-collapse:collapse;white-space:nowrap;font-size:13px;width:100%}th,td{padding:8px 12px;border-bottom:1px solid #e7edf3;text-align:left}
    th{background:#edf3f9}tr:nth-child(even){background:#f8fafc}img{max-width:100%;height:auto}figure{margin:32px 0}figcaption{color:#526479}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f8fb;padding:20px;border-radius:8px}summary{cursor:pointer;font-weight:600}'''
    document = '<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
    document += '<title>Experiment 01</title><style>'+style+'</style><body>'+''.join(sections)+'</body></html>'
    (archive/'report.html').write_text(document,encoding='utf-8')
    print(archive/'report.html')


if __name__ == '__main__':
    main()
