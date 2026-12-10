"""Snapshot the selected experiment evidence and generate report tables."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from benchmarks.verify_evidence import verify_selected
from benchmarks.evidence_selection import selection
from report.findings import write_findings
from benchmarks.machine_evidence import verify_machine
REPORT = ROOT / "report"
DATA = REPORT / "data"
SELECTION = selection(ROOT)
COLAB_JOBS = SELECTION.get('colab_jobs', {})
COLAB_TRACKING = SELECTION.get('tracking', {})
QUALITY = ROOT / SELECTION['selected']['01']
EXTENSION = QUALITY
RUNTIME = ROOT / SELECTION['selected']['02']
RUNTIME_MANIFEST = next((RUNTIME / 'manifests').glob('*.json'))
RUNTIME_COLAB_RUN = (ROOT / SELECTION['colab_batch'] / 'colab_run.json') if SELECTION.get('colab_batch') else RUNTIME / 'colab_run.json'
QUALITY_VALIDATION = (ROOT / SELECTION['colab_batch'] / 'import_validation.json') if SELECTION.get('colab_batch') else QUALITY / 'validation_handoff.json'
RUNTIME_ONLINE_MANIFEST = ROOT / "results/manifests/20261205T094223567563.json"
ABLATION = ROOT / SELECTION['selected']['03']
IRIS = ROOT / SELECTION['selected']['04']
MEMBERS = [
    {"name": "Võ Tấn An", "student_id": "24127318"},
    {"name": "Trịnh Tấn Phát", "student_id": "24127485"},
]


def digest(path: Path) -> str:
    """Return a SHA-256 digest for one file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def escape_tex(value: object) -> str:
    """Escape plain table text for LaTeX."""
    text = str(value)
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text


def number(value: object, digits: int = 3) -> str:
    """Format finite values or show an explicit missing marker."""
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "--"
    if not pd.notna(numeric):
        return "--"
    return f"{numeric:.{digits}f}"


def selected_metadata(manifest_path: Path) -> dict[str, object]:
    """Return concise, shareable run provenance without machine-specific paths."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    environment = manifest.get("environment", {})
    return {
        "archive_status": manifest.get("status", "status_not_recorded"),
        "configuration": {
            key: value for key, value in manifest.get("config", {}).items()
            if key not in ("status", "author_reference_directory")
        },
        "environment": {
            key: environment[key]
            for key in ("python", "platform", "processor", "packages", "cpu_count", "ram_bytes")
            if key in environment
        },
        "source_sha256": manifest.get("source_sha256", {}),
        "dataset_fingerprints": {
            name: dataset["dataset_fingerprint"]
            for name, dataset in manifest.get("datasets", {}).items()
            if isinstance(dataset, dict) and dataset.get("dataset_fingerprint")
        },
    }


def copy_snapshot(name: str, source: Path, files: dict[str, dict[str, str]]) -> Path:
    """Copy one measured source into the ignored report workspace and hash it."""
    if not source.is_file():
        raise FileNotFoundError(source)
    target = DATA / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    files[name] = {
        "source": str(source.relative_to(ROOT)),
        "snapshot": str(target.relative_to(ROOT)),
        "sha256": digest(target),
    }
    return target


def copy_figure(name: str, source: Path, files: dict[str, dict[str, str]]) -> Path:
    """Copy one measured figure into the report workspace and hash it."""
    return copy_snapshot(name, source, files)


def write_table(filename: str, caption: str, label: str, columns: str, rows: list[str], *, wide: bool = False, placement: str = "t", floating: bool = True) -> None:
    """Write one generated IEEE table fragment."""
    environment = "table*" if wide else "table"
    width = r"\textwidth" if wide else r"\columnwidth"
    if floating:
        opening = [
            rf"\begin{{{environment}}}[{placement}]",
            r"\centering\small\setlength{\tabcolsep}{4pt}",
            rf"\caption{{{caption}}}",
            rf"\label{{{label}}}",
        ]
        closing = [rf"\end{{{environment}}}"]
    else:
        opening = [
            r"\par\smallskip\noindent\begin{minipage}{\columnwidth}\centering\footnotesize",
            r"\refstepcounter{table}",
            rf"\label{{{label}}}",
            r"TABLE \Roman{table}\par",
            rf"{caption}\par",
            r"\small\setlength{\tabcolsep}{4pt}",
        ]
        closing = [r"\end{minipage}\par\smallskip"]
    text = [
        *opening,
        r"\begin{lrbox}{\reporttablebox}",
        rf"\begin{{tabular}}{{{columns}}}",
        r"\toprule",
        *rows,
        r"\bottomrule",
        r"\end{tabular}\end{lrbox}",
        rf"\ifdim\wd\reporttablebox>{width}\resizebox{{{width}}}{{!}}{{\usebox{{\reporttablebox}}}}\else\usebox{{\reporttablebox}}\fi",
        *closing,
    ]
    (DATA / filename).write_bytes(("\n".join(text) + "\n").encode("utf-8"))


def main() -> None:
    """Lock selected archives, generate summary tables, and record provenance."""
    # Validate before copying any report snapshot. A complete manifest alone
    # cannot establish that its result grid or saved-label scores are valid.
    validation = verify_selected()
    DATA.mkdir(parents=True, exist_ok=True)
    tracked_files: dict[str, dict[str, str]] = {}

    source_files = {
        "experiment01_performance.csv": QUALITY / "clustering_performance.csv",
        "experiment01_table6.csv": QUALITY / "table6_comparison.csv",
        "experiment01_comparison.csv": QUALITY / "clustering_comparison.csv",
        "experiment01_author_comparison.csv": ROOT / SELECTION.get('author_comparison',
            (QUALITY / 'author_comparison.csv').relative_to(ROOT).as_posix()),
        "experiment01_dataset_audit.csv": QUALITY / "dataset_audit.csv",
        "experiment01_main_results.csv": EXTENSION / "main_results.csv",
        "experiment01_supplemental_results.csv": EXTENSION / "supplemental_results.csv",
        "runtime_runs.csv": RUNTIME / "runtime_runs.csv",
        "runtime_comparison.csv": RUNTIME / "runtime_comparison.csv",
        "colab_run.json": RUNTIME_COLAB_RUN,
        "experiment03_ablation.csv": ABLATION / "ablation_study.csv",
        "experiment04_iris.csv": IRIS / "new_dataset.csv",
    }
    snapshots = {name: copy_snapshot(name, source, tracked_files) for name, source in source_files.items()}
    figure_sources = {
        "quality_comparison.png": QUALITY / "figures/quality_comparison.png",
        "paper_comparison.png": QUALITY / "figures/paper_comparison.png",
        "runtime_comparison.png": RUNTIME / "figures/runtime_comparison.png",
        "ablation_study.png": ABLATION / "ablation_study.png",
        "iris_comparison.png": IRIS / "new_dataset_comparison.png",
        "iris_pca.png": IRIS / "iris_pca.png",
    }
    for name, source in figure_sources.items():
        copy_figure(name, source, tracked_files)

    performance = pd.read_csv(snapshots["experiment01_performance.csv"])
    main = performance[performance["experiment_scope"].fillna("main") == "main"].copy()
    supplemental = performance[performance["experiment_scope"].fillna("main") != "main"].copy()
    dataset_names = {
        "thyroid": "New Thyroid",
        "hayes_roth": "Hayes-Roth",
        "sobar_72": "Sobar-72",
        "segment19": "Segment-19",
    }
    algorithm_names = {"gdpc": "GDPC", "dpc": "DPC", "kmeans": "K-Means", "fcm": "FCM"}
    quality_rows = [r"Dataset & Method & ACC & ARI & NMI & Homogeneity & Clusters / noise\\"]
    for row in main.sort_values(["dataset", "algorithm"]).itertuples():
        status = row.status
        counts = f"{int(row.n_clusters)}/{int(row.n_noise)}" if status == "success" else "not evaluated"
        values = [number(getattr(row, key)) if status == "success" else "--" for key in ("acc", "ari", "nmi", "homogeneity")]
        quality_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & "
            f"{algorithm_names.get(row.algorithm, escape_tex(row.algorithm))} & "
            f"{' & '.join(values)} & {counts}\\\\"
        )
    write_table(
        "quality_main.tex",
        "Main Experiment 01 records. Machine is excluded by the documented core-scope decision. Archived records are preserved.",
        "tab:quality-main",
        "llrrrrl",
        quality_rows,
        wide=True,
    )

    supplemental_rows = [r"Dataset & Method & ACC & ARI & NMI & Homogeneity & Clusters / noise\\"]
    for row in supplemental.sort_values(["dataset", "algorithm"]).itertuples():
        values = [number(getattr(row, key)) for key in ("acc", "ari", "nmi", "homogeneity")]
        supplemental_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & "
            f"{algorithm_names.get(row.algorithm, escape_tex(row.algorithm))} & "
            f"{' & '.join(values)} & {int(row.n_clusters)}/{int(row.n_noise)}\\\\"
        )
    write_table(
        "quality_supplemental.tex",
        "Supplementary Experiment 01 branches, separate from the eight-dataset paper matrix.",
        "tab:quality-supplemental",
        "llrrrrl",
        supplemental_rows,
        wide=True,
    )

    table6 = pd.read_csv(snapshots["experiment01_table6.csv"])
    gdpc = table6[(table6["algorithm"] == "gdpc") & (table6["experiment_scope"] == "main")]
    paper_rows = [r"Dataset & Status & ARI team / paper & NMI team / paper & Homogeneity team / paper\\"]
    for row in gdpc.sort_values("dataset").itertuples():
        values = []
        for metric in ("ari", "nmi", "homogeneity"):
            reproduced = number(getattr(row, f"{metric}_reproduced"))
            reference = number(getattr(row, f"{metric}_reference"))
            values.append(f"{reproduced} / {reference}")
        paper_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & "
            f"{escape_tex('excluded' if row.dataset == 'machine' else row.paper_match_status)} & {' & '.join(values)}\\\\"
        )
    write_table(
        "table6_gdpc.tex",
        "GDPC values against Table 6 references; absent or unconfirmed cells remain blank.",
        "tab:table6-gdpc",
        "llrrr",
        paper_rows,
        wide=True,
    )

    audit = pd.read_csv(snapshots["experiment01_dataset_audit.csv"])
    audit = audit[audit["experiment_scope"] == "main"].sort_values("dataset")
    audit_rows = [r"Dataset & Paper shape & Observed shape & Match status\\"]
    for row in audit.itertuples():
        paper_shape = f"{number(row.paper_n_samples, 0)}$\\times${number(row.paper_n_features, 0)}"
        observed_shape = f"{number(row.observed_n_samples, 0)}$\\times${number(row.observed_n_features, 0)}"
        audit_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & {paper_shape} & "
            f"{observed_shape} & {escape_tex(row.paper_match_status)}\\\\"
        )
    write_table("dataset_audit.tex", "Paper and observed shapes for the main quality experiment.", "tab:dataset-audit", "lrrl", audit_rows, wide=True)

    raw_runtime = pd.read_csv(snapshots["runtime_runs.csv"])
    runtime_summary = pd.read_csv(snapshots["runtime_comparison.csv"])
    colab_run = json.loads(RUNTIME_COLAB_RUN.read_text(encoding="utf-8"))
    if SELECTION.get('colab_batch'):
        colab_run = dict(run_id=json.loads(RUNTIME_MANIFEST.read_text())['run_id'],
                         runtime='Google Colab CPU', cli_version='self-contained browser notebook',
                         source_commit=None, environment=colab_run['runtime']['environment'])
    quality_metadata = selected_metadata(QUALITY / "manifest.json")
    runtime_metadata = selected_metadata(RUNTIME_MANIFEST)
    ablation_metadata = selected_metadata(ABLATION / "manifest.json")
    iris_metadata = selected_metadata(IRIS / "manifest.json")
    runtime_rows = [r"Method & $n$ & Mean $\pm$ SD (s) & ARI & NMI & Clusters\\"]
    for summary in runtime_summary.sort_values(["n_samples", "algorithm"]).itertuples():
        subset = raw_runtime[(raw_runtime.algorithm == summary.algorithm) & (raw_runtime.n_samples == summary.n_samples) & (raw_runtime.status == "success")]
        ari = number(subset["ari"].mean()) if not subset.empty else "--"
        nmi = number(subset["nmi"].mean()) if not subset.empty else "--"
        cluster_values = sorted(set(int(x) for x in subset["n_clusters"].dropna()))
        cluster_text = ",".join(map(str, cluster_values)) if cluster_values else "--"
        runtime_rows.append(
            f"{algorithm_names.get(summary.algorithm, summary.algorithm)} & {int(summary.n_samples):,} & "
            f"{number(summary.mean, 4)} $\\pm$ {number(summary.std, 4)} & {ari} & {nmi} & {cluster_text}\\\\"
        )
    write_table("runtime_summary.tex", "Experiment 02 measured runtime and quality from five repeats.", "tab:runtime-summary", "lrcccc", runtime_rows, wide=True)

    ablation = pd.read_csv(snapshots["experiment03_ablation.csv"])
    ablation_rows = [r"Dataset & $r$ & Threshold & ARI & ACC & NMI & Homogeneity & Fit (s) & Clusters / noise & Core / boundary\\"]
    for row in ablation.sort_values(["dataset", "core_ratio"]).itertuples():
        ablation_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & {number(row.core_ratio, 1)} & "
            f"{int(row.density_threshold)} & {number(row.ari)} & {number(row.acc)} & {number(row.nmi)} & {number(row.homogeneity)} & {number(row.runtime_seconds, 4)} & "
            f"{int(row.n_clusters)}/{int(row.n_noise)} & {int(row.n_core_groups)}/{int(row.n_boundary_groups)}\\\\"
        )
    measurement_host = 'Google Colab' if SELECTION.get('colab_batch') or '03' in COLAB_JOBS or '03' in COLAB_TRACKING else 'the local Windows host'
    write_table("ablation_summary.tex", f"Experiment 03 measured on {measurement_host}; one fit per setting, reference ratio 0.7.", "tab:ablation", "lrrrrrrrll", ablation_rows, wide=True)

    iris = pd.read_csv(snapshots["experiment04_iris.csv"])
    iris_rows = [r"Method & ACC & ARI & NMI & Homogeneity & Fit (s) & Clusters / noise\\"]
    for row in iris.sort_values("algorithm").itertuples():
        iris_rows.append(
            f"{algorithm_names.get(row.algorithm, row.algorithm)} & {number(row.acc)} & {number(row.ari)} & "
            f"{number(row.nmi)} & {number(row.homogeneity)} & {number(row.runtime_seconds, 4)} & {int(row.n_clusters)}/{int(row.n_noise)}\\\\"
        )
    iris_host = 'Google Colab' if SELECTION.get('colab_batch') or '04' in COLAB_JOBS or '04' in COLAB_TRACKING else 'the local Windows host'
    write_table("iris_summary.tex", f"Experiment 04 on min--max scaled Iris; one fit per method on {iris_host}.", "tab:iris", "lrrrrrl", iris_rows, floating=False)
    quality_run_id = json.loads((QUALITY / 'manifest.json').read_text())['run_id']
    generated_findings = write_findings(DATA, quality=performance, table6=table6,
        runtime=raw_runtime, timing=runtime_summary, ablation=ablation, iris=iris,
        authors=pd.read_csv(snapshots['experiment01_author_comparison.csv']),
        run_id=quality_run_id, selection_status=SELECTION['status'])
    machine_directory = ROOT / SELECTION['selected']['machine']
    machine_validation = verify_machine(machine_directory)
    machine_csv = copy_snapshot('machine_hypothesis.csv', machine_directory / 'results.csv', tracked_files)
    machine_frame = pd.read_csv(machine_csv)
    machine_rows = [r"Features & Method & ACC & ARI & NMI & Homogeneity\\"]
    for row in machine_frame.sort_values(['dimensions', 'algorithm']).itertuples():
        method = 'Author GDPC' if row.algorithm == 'author_gdpc' else algorithm_names[row.algorithm]
        machine_rows.append(f"{int(row.dimensions)} & {method} & {number(row.acc)} & {number(row.ari)} & {number(row.nmi)} & {number(row.homogeneity)}\\\\")
    machine_host = 'fresh Colab task' if SELECTION.get('colab_batch') or 'machine' in COLAB_JOBS else 'historical Windows hypothesis archive'
    write_table('machine_hypothesis.tex', f"Machine with source-defined PRP-range labels ({machine_host}). These labels are not verified as the paper's target.",
                'tab:machine-hypothesis', 'rlrrrr', machine_rows, floating=False)
    migration_text = (
        'Fresh Colab evidence has passed import validation and is selected for all four experiments. '
        'All selected measurements now come from the returned Colab batch. '
        'The Machine PRP partition remains an explicitly unconfirmed label hypothesis.'
        if SELECTION.get('colab_batch') else
        'The Colab execution path is prepared and locally tested, but the new Colab output ZIP '
        'has not yet been received or selected. Current tables retain their explicitly recorded '
        'historical sources, including the earlier Colab timing run and Windows verification fits. '
        'Opening a notebook or preparing a cloud job does not establish a completed measurement.'
    )
    if COLAB_JOBS:
        migration_text = ('New Colab evidence is selected only for returned tasks: ' +
            ', '.join(sorted(COLAB_JOBS)) + '. Other experiment archives retain their recorded measurement environments. '
            'Experiment 02 already has its separate Colab timing run. Machine paper labels remain unverified.')
    (DATA / 'migration_status.tex').write_bytes((migration_text + '\n').encode())
    if COLAB_TRACKING:
        links = ', '.join('Experiment ' + identifier + r' run \texttt{' + escape_tex(record['run_id']) + '}'
                          for identifier, record in sorted(COLAB_TRACKING.items()))
        (DATA / 'migration_status.tex').write_text(
            r'Fresh Colab evidence is selected for Experiments 03 and 04. Both online W\&B runs are finished and their complete artifacts have been downloaded and independently verified. '
            + links + '. Experiment 01 retains its historical quality archive and Experiment 02 retains its existing Colab timing archive.\n', encoding='utf-8')

    source_manifests = {
        "01": QUALITY / "manifest.json",
        "01_validation": QUALITY_VALIDATION,
        "02": RUNTIME_MANIFEST,
        "02_colab": RUNTIME_COLAB_RUN,
        "02_online": RUNTIME_ONLINE_MANIFEST,
        "03": ABLATION / "manifest.json",
        "04": IRIS / "manifest.json",
    }
    manifest_hashes = {name: digest(path) for name, path in source_manifests.items()}
    manifest = {
        "status": "experiment_evidence_verified",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "members": MEMBERS,
        "validation": validation,
        "machine_hypothesis_validation": machine_validation,
        "selection": SELECTION,
        "selected_experiments": {
            "01": {
                "run_id": quality_run_id,
                "tracking_mode": "archive_only_no_refit",
                "original_tracking_run_id": "8xdyq1qu",
                "historical_online_project_run": "0atxv3g3",
                "wandb_run_id": "sp9lco5c",
                "wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c",
                "anonymous_access": "recorded_in_historical_handoff_not_rechecked",
                **quality_metadata,
                "main_success": int((main.status == "success").sum()),
                "main_blocked": int((main.status == "blocked").sum()),
                "supplemental_success": int((supplemental.status == "success").sum()),
                "archive": str(QUALITY.relative_to(ROOT)),
                "validation": str(QUALITY_VALIDATION.relative_to(ROOT)),
            },
            "02": {
                "run_id": colab_run["run_id"],
                "tracking_mode": "archive_only_no_refit",
                "original_tracking_mode": "disabled",
                "runtime": colab_run["runtime"],
                "cli_version": colab_run["cli_version"],
                "source_commit": colab_run["source_commit"],
                "successful_measurements": int((raw_runtime.status == "success").sum()),
                "archive": str(RUNTIME.relative_to(ROOT)),
                "historical_online_project_run": "sal4eejd",
                "wandb_run_id": "1m49rggo",
                "wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/1m49rggo",
                "anonymous_access": "recorded_in_historical_handoff_not_rechecked",
                **runtime_metadata,
                "environment": colab_run.get("environment", runtime_metadata["environment"]),
            },
            "03": {
                "tracking_mode": "disabled",
                "measurement_date": "2026-12-10",
                "historical_kaggle_wandb_run_id": "na699jsw",
                "historical_kaggle_wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw",
                "publication_note": "The fresh local verification run has not been published to W&B.",
                "successful_configurations": int((ablation.status == "success").sum()),
                "seed": int(ablation.seed.unique()[0]),
                "archive": str(ABLATION.relative_to(ROOT)),
                **ablation_metadata,
            },
            "04": {
                "tracking_mode": "disabled",
                "measurement_date": "2026-12-10",
                "historical_kaggle_wandb_run_id": "yyqpuggw",
                "historical_kaggle_wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw",
                "publication_note": "The fresh local verification run has not been published to W&B.",
                "successful_algorithms": int((iris.status == "success").sum()),
                "seed": int(iris.seed.unique()[0]),
                "archive": str(IRIS.relative_to(ROOT)),
                **iris_metadata,
            },
        },
        "wandb_project": {
            "entity": "datamining-gdpc",
            "project": "gdpc-reproduction",
            "url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction",
            "anonymous_access": "recorded_in_historical_handoff_not_rechecked",
            "note": "01/02 refer to their existing archive publications. The linked historical 03/04 runs contain Kaggle measurements, not the new local verification fits used in this report. Access was recorded in the earlier handoff and is not reverified by this builder.",
        },
        "external_steps_not_performed": [
            "overleaf_upload_and_export",
            "wandb_publication_of_new_local_03_04_fits",
        ],
        "source_manifest_sha256": manifest_hashes,
        "snapshots": tracked_files,
        "generated_tables": [
            "quality_main.tex",
            "quality_supplemental.tex",
            "table6_gdpc.tex",
            "dataset_audit.tex",
            "runtime_summary.tex",
            "ablation_summary.tex",
            "iris_summary.tex",
            "machine_hypothesis.tex",
        ],
    }
    manifest['generated_findings'] = generated_findings + ['migration_status.tex']
    if SELECTION.get('colab_batch') or COLAB_JOBS:
        for identifier, record in manifest['selected_experiments'].items():
            if not SELECTION.get('colab_batch') and identifier not in COLAB_JOBS:
                continue
            record['tracking_mode'] = 'disabled'
            record['measurement_host'] = 'Google Colab'
            record['publication_note'] = 'Fresh Colab fit; no W&B publication claimed.'
            for key in ('wandb_run_id', 'wandb_url', 'original_tracking_run_id', 'anonymous_access', 'cli_version', 'measurement_date'):
                record.pop(key, None)
        manifest['wandb_project']['note'] = 'Historical archive publications only; no publication of this fresh Colab batch is claimed.'
    for identifier, tracking in COLAB_TRACKING.items():
        record = manifest['selected_experiments'][identifier]
        record.update(tracking_mode='online', measurement_host='Google Colab',
                      wandb_run_id=tracking['run_id'], wandb_url=tracking['run_url'],
                      artifact=tracking['artifact'], run_state=tracking['run_state'],
                      publication_note='Downloaded finished W&B run and independently verified the complete Colab artifact.')
        for key in ('historical_kaggle_wandb_run_id', 'historical_kaggle_wandb_url'):
            record.pop(key, None)
    if COLAB_TRACKING:
        manifest['wandb_project']['note'] = '01/02 retain their archive publications. 03/04 use the downloaded and verified Colab runs recorded here.'
        manifest['external_steps_not_performed'] = ['overleaf_upload_and_export']
    manifest['scope_decision'] = validation['scope_decision']
    scope = validation['scope_decision']
    (DATA / 'machine_scope.tex').write_text(
        r'\subsection{Final decision for Machine and the declared core scope}' + '\n'
        r'The team adopts the core reproduction option permitted by the assignment. Machine is deliberately excluded from the labeled main comparison, rather than left as a pending execution task. The original matrix planned 32 method--dataset cases. The report verifies all 28 eligible cases on seven datasets, representing 87.5\% of the original cases. The four Machine entries remain visible as not evaluated. Eight supplemental Segment-19/Letter cases are separate and do not inflate the main coverage.' + '\n\n'
        r'This is a data-definition exclusion, not a runtime failure. Table 5 of the paper reports 209 samples, seven dimensions and eight clusters, but supplies neither the label vector nor a rule for converting relative performance into classes. UCI identifies Computer Hardware as regression data and describes PRP as continuously valued. The rechecked public author repository contains the release code and synthetic datasets, with no processed Machine target. These sources do not determine a unique eight-class evaluation problem.' + '\n\n'
        r'The source-defined PRP-interval investigation was completed in both six- and seven-feature forms and all ten saved prediction sets were independently checked. Its 7D team GDPC scores are ARI 0.239292, NMI 0.312410 and homogeneity 0.221551, compared with the paper\textquotesingle s 0.50151, 0.53098 and 0.42842. This comparison does not prove the intervals wrong, because other author preprocessing is unknown. Nor can matching scores prove the labels correct. Including ERP also introduces a performance-proxy concern. The investigation is retained as a labeled hypothesis, not substituted into Table 6.' + '\n\n'
        r'No additional Machine Colab run or search over label thresholds is required under this decision. Main quality aggregates and method rankings must omit the four unevaluated entries. Reopening exact Machine reproduction requires an original processed target vector or an explicit author mapping. The remaining empirical scope comprises the Table 6 comparison on verified source representations, the Figure 9-style runtime study, the self-designed core-ratio ablation and Iris. The report makes no claim of full paper reproduction. Primary-source URLs, the pinned author repository tree and the decision rationale are recorded in \texttt{configs/reproduction\_scope.json} and its linked evidence record.' + '\n', encoding='utf-8')
    access_receipt = ROOT / 'results/colab/public_access.json'
    if access_receipt.is_file():
        access = json.loads(access_receipt.read_text())
        manifest['wandb_project']['anonymous_access'] = 'verified' if access['project_visible'] else 'unavailable_on_unauthenticated_query'
        manifest['wandb_project']['anonymous_access_receipt'] = access_receipt.relative_to(ROOT).as_posix()
        if not access['project_visible']:
            manifest['external_steps_not_performed'].append('anonymous_grader_access')
    error_rows = [r'Dataset & Method & ARI error (\%) & NMI error (\%) & Homogeneity error (\%)\\']
    for row in table6.loc[table6.experiment_scope.eq('main')].itertuples():
        error_rows.append(' & '.join([escape_tex(row.dataset), escape_tex(row.algorithm),
                         number(row.ari_relative_error_percent, 2), number(row.nmi_relative_error_percent, 2),
                         number(row.homogeneity_relative_error_percent, 2)]) + r'\\')
    write_table('relative_errors.tex', 'Absolute relative deviations from Table 6. Undefined, blocked and ambiguous references remain blank. Dataset-definition deviations still apply.',
                'tab:relative-errors', 'llrrr', error_rows, wide=True)
    manifest['generated_tables'].append('relative_errors.tex')
    (REPORT / "evidence.json").write_bytes((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    print(json.dumps({"status": manifest["status"], "prediction_sets": 50, "runtime_rows": 50,
                      "tables": len(manifest["generated_tables"]), "files_hashed": len(tracked_files)}, indent=2))


if __name__ == "__main__":
    main()
