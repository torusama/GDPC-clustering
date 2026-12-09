"""Snapshot the selected experiment evidence and generate report tables."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
DATA = REPORT / "data"
QUALITY = ROOT / "results/experiment01_review/task06-kaggle-20261204-final"
EXTENSION = ROOT / "results/experiment01_extension/task06-final-20261204/runs/20261204T085555358899"
RUNTIME = ROOT / "results/experiment02_colab/20261206T075218409055"
RUNTIME_MANIFEST = RUNTIME / "manifests/20261206T075218409055.json"
RUNTIME_COLAB_RUN = RUNTIME / "colab_run.json"
RUNTIME_ONLINE_MANIFEST = ROOT / "results/manifests/20261205T094223567563.json"
ABLATION = ROOT / "results/kaggle/downloads/03-v1/results/experiment"
IRIS = ROOT / "results/kaggle/downloads/04-v1/results/experiment"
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
        "archive_status": manifest.get("status", "complete"),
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
            r"\centering\scriptsize\setlength{\tabcolsep}{3pt}",
            rf"\caption{{{caption}}}",
            rf"\label{{{label}}}",
        ]
        closing = [rf"\end{{{environment}}}"]
    else:
        opening = [
            r"\par\smallskip\begingroup\centering\footnotesize",
            r"\refstepcounter{table}",
            rf"\label{{{label}}}",
            r"TABLE \Roman{table}\par",
            rf"{caption}\par",
            r"\scriptsize\setlength{\tabcolsep}{3pt}",
        ]
        closing = [r"\par\endgroup\smallskip"]
    text = [
        *opening,
        rf"\resizebox{{{width}}}{{!}}{{%",
        rf"\begin{{tabular}}{{{columns}}}",
        r"\toprule",
        *rows,
        r"\bottomrule",
        r"\end{tabular}}",
        *closing,
    ]
    (DATA / filename).write_text("\n".join(text) + "\n", encoding="utf-8")


def main() -> None:
    """Lock selected archives, generate summary tables, and record provenance."""
    DATA.mkdir(parents=True, exist_ok=True)
    tracked_files: dict[str, dict[str, str]] = {}

    source_files = {
        "experiment01_performance.csv": QUALITY / "clustering_performance.csv",
        "experiment01_table6.csv": QUALITY / "table6_comparison.csv",
        "experiment01_comparison.csv": QUALITY / "clustering_comparison.csv",
        "experiment01_author_comparison.csv": QUALITY / "author_comparison.csv",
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
        counts = f"{int(row.n_clusters)}/{int(row.n_noise)}" if status == "success" else "blocked"
        values = [number(getattr(row, key)) if status == "success" else "--" for key in ("acc", "ari", "nmi", "homogeneity")]
        quality_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & "
            f"{algorithm_names.get(row.algorithm, escape_tex(row.algorithm))} & "
            f"{' & '.join(values)} & {counts}\\\\"
        )
    write_table(
        "quality_main.tex",
        "Main Experiment 01 records. Machine remains blocked because its paper labels are unverified.",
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
            f"{escape_tex(row.paper_match_status)} & {' & '.join(values)}\\\\"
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
    ablation_rows = [r"Dataset & $r$ & ARI & ACC & NMI & Homogeneity & Clusters / noise & Core / boundary\\"]
    for row in ablation.sort_values(["dataset", "core_ratio"]).itertuples():
        ablation_rows.append(
            f"{escape_tex(dataset_names.get(row.dataset, row.dataset))} & {number(row.core_ratio, 1)} & "
            f"{number(row.ari)} & {number(row.acc)} & {number(row.nmi)} & {number(row.homogeneity)} & "
            f"{int(row.n_clusters)}/{int(row.n_noise)} & {int(row.n_core_groups)}/{int(row.n_boundary_groups)}\\\\"
        )
    write_table("ablation_summary.tex", "Experiment 03 core-ratio ablation; the reference setting is 0.7.", "tab:ablation", "lr rrrrll", ablation_rows, wide=True)

    iris = pd.read_csv(snapshots["experiment04_iris.csv"])
    iris_rows = [r"Method & ACC & ARI & NMI & Homogeneity & Clusters / noise\\"]
    for row in iris.sort_values("algorithm").itertuples():
        iris_rows.append(
            f"{algorithm_names.get(row.algorithm, row.algorithm)} & {number(row.acc)} & {number(row.ari)} & "
            f"{number(row.nmi)} & {number(row.homogeneity)} & {int(row.n_clusters)}/{int(row.n_noise)}\\\\"
        )
    write_table("iris_summary.tex", "Experiment 04 performance on min-max scaled Iris.", "tab:iris", "lrrrrl", iris_rows, floating=False)

    source_manifests = {
        "01": QUALITY / "manifest.json",
        "01_validation": QUALITY / "validation_handoff.json",
        "02": RUNTIME_MANIFEST,
        "02_colab": RUNTIME_COLAB_RUN,
        "02_online": RUNTIME_ONLINE_MANIFEST,
        "03": ABLATION / "manifest.json",
        "04": IRIS / "manifest.json",
        "03_04_validation": ROOT / "results/kaggle/validation_supplemental.json",
    }
    manifest_hashes = {name: digest(path) for name, path in source_manifests.items()}
    manifest = {
        "status": "report_source_ready_final_pdf_pending",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "members": MEMBERS,
        "selected_experiments": {
            "01": {
                "run_id": "20261204T085555358899",
                "tracking_mode": "archive_only_no_refit",
                "original_tracking_run_id": "8xdyq1qu",
                "historical_online_project_run": "0atxv3g3",
                "wandb_run_id": "sp9lco5c",
                "wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/sp9lco5c",
                "anonymous_access": "verified",
                **quality_metadata,
                "main_success": int((main.status == "success").sum()),
                "main_blocked": int((main.status == "blocked").sum()),
                "supplemental_success": int((supplemental.status == "success").sum()),
                "archive": str(QUALITY.relative_to(ROOT)),
                "validation": str((QUALITY / "validation_handoff.json").relative_to(ROOT)),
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
                "anonymous_access": "verified",
                **runtime_metadata,
                "environment": colab_run.get("environment", runtime_metadata["environment"]),
            },
            "03": {
                "tracking_mode": "archive_only_no_refit",
                "original_tracking_run_id": "5ub62p5j",
                "wandb_run_id": "na699jsw",
                "wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/na699jsw",
                "anonymous_access": "verified",
                "successful_configurations": int((ablation.status == "success").sum()),
                "seed": int(ablation.seed.unique()[0]),
                "archive": str(ABLATION.relative_to(ROOT)),
                **ablation_metadata,
            },
            "04": {
                "tracking_mode": "archive_only_no_refit",
                "original_tracking_run_id": "zp51lbrv",
                "wandb_run_id": "yyqpuggw",
                "wandb_url": "https://forge.coreweave.com/wandb/datamining-gdpc/gdpc-reproduction/runs/yyqpuggw",
                "anonymous_access": "verified",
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
            "anonymous_access": "verified_anonymous_graphql_project_and_run_listing",
            "note": "Selected 01-04 archives are published as labeled archive-only runs. Tables, figures, configurations, provenance, and artifacts were verified; no models were refit. Historical online 01/02 runs remain available but do not represent the selected final archives.",
        },
        "missing": [
            "final_overleaf_exported_pdf_after_updated_source_upload",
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
        ],
    }
    (REPORT / "evidence.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": manifest["status"], "runs": manifest["selected_experiments"], "tables": manifest["generated_tables"], "files_hashed": len(tracked_files)}, indent=2))


if __name__ == "__main__":
    main()
