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
    sections = [f'<h1>Experiment 01 — Clustering Quality</h1><p>Run {html.escape(summary["run_id"])}</p>',
                f'<p><strong>{summary["successful"]} successful, {summary["blocked"]} blocked, {summary["errors"]} errors.</strong></p>',
                '<p>Paper values, author-code results, and team measurements are kept distinct. '
                'Comparisons are informative where full dataset identity or preprocessing is unconfirmed. '
                'Letter is a separate hypothesis branch; Machine has no verified eight-class labels.</p>']
    for title, filename in [('Data and provenance','dataset_audit.csv'),
                            ('Main results','main_results.csv'),
                            ('Supplemental sensitivity and hypothesis branches','supplemental_results.csv'),
                            ('Paper references and team results','table6_comparison.csv'),
                            ('Three-way comparison: paper, author code, and team','author_comparison.csv')]:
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
    for name, caption in [('quality_comparison.png','Figure 1. Measured scores on eligible datasets; blocked entries are not replaced with zero.'),
                          ('paper_comparison.png','Figure 2. Paper references and reproduced values; the diagonal indicates equality.')]:
        encoded = base64.b64encode((archive/'figures'/name).read_bytes()).decode('ascii')
        sections.append(f'<figure><img src="data:image/png;base64,{encoded}"><figcaption>{caption}</figcaption></figure>')
    analysis = (archive/'analysis.md').read_text(encoding='utf-8')
    sections.append('<h2>Analysis and limitations</h2><pre>'+html.escape(analysis)+'</pre>')
    if (archive/'review_analysis.md').exists():
        review = (archive/'review_analysis.md').read_text(encoding='utf-8')
        sections.append('<h2>Review: evidence and hypotheses</h2><pre>'+html.escape(review)+'</pre>')
    if (archive/'discrepancy_audit.csv').exists():
        audit = pd.read_csv(archive/'discrepancy_audit.csv')
        sections.append('<h2>Sentinel-evaluation sensitivity</h2><div class="table">'+audit.to_html(index=False,na_rep='—',float_format='{:.6f}'.format)+'</div>')
    if (archive/'machine_hypothesis/results.csv').exists():
        machine = pd.read_csv(archive/'machine_hypothesis/results.csv')
        sections.append('<h2>Machine: separate test of UCI PRP ranges</h2>'
                        '<p><strong>These labels are not confirmed as the paper target.</strong> '
                        'UCI machine.names lists eight PRP intervals with counts 31/121/27/13/7/4/2/4. '
                        'The 7d branch uses six hardware features plus ERP; the 6d branch omits ERP. '
                        'Both exclude PRP and identifiers from X. ERP is estimated performance related to PRP, '
                        'so the 7d schema is not verified as the paper protocol. '
                        'The scores below evaluate an interval-derived partition and do not fill the blocked main-table rows.</p>'
                        '<p>The authors\' GDPC function yields ARI 0.12752 on the 7d branch, versus 0.50151 in the paper. '
                        'The hypothesis is executable but does not reproduce the Table 6 value. '
                        '<a href="machine_hypothesis/report.html">See label sources, internal metrics, and limitations</a>.</p>')
        columns = ['dimensions', 'algorithm', 'acc', 'ari', 'nmi', 'homogeneity', 'n_clusters', 'n_noise']
        sections.append('<div class="table">'+machine[columns].to_html(
            index=False, na_rep='—', float_format='{:.6f}'.format)+'</div>')
    source = Path('notebooks/01_clustering_performance.py').read_text(encoding='utf-8')
    sections.append('<details><summary>Historical Marimo notebook source</summary><pre>'+html.escape(source)+'</pre></details>')
    style = '''body{font:16px/1.6 system-ui,sans-serif;background:#fff;color:#172033;margin:32px auto;max-width:1400px;padding:0 24px}
    h1,h2{color:#16385b}h2{margin-top:42px}.table{overflow:auto;border:1px solid #dbe3ec;border-radius:8px}
    table{border-collapse:collapse;white-space:nowrap;font-size:13px;width:100%}th,td{padding:8px 12px;border-bottom:1px solid #e7edf3;text-align:left}
    th{background:#edf3f9}tr:nth-child(even){background:#f8fafc}img{max-width:100%;height:auto}figure{margin:32px 0}figcaption{color:#526479}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f8fb;padding:20px;border-radius:8px}summary{cursor:pointer;font-weight:600}'''
    document = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
    document += '<title>Experiment 01</title><style>'+style+'</style><body>'+''.join(sections)+'</body></html>'
    (archive/'report.html').write_text(document,encoding='utf-8')
    print(archive/'report.html')


if __name__ == '__main__':
    main()
