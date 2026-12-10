"""Generate numeric report statements from the same selected CSVs as tables."""
from pathlib import Path

import numpy as np

NAMES = {'gdpc': 'GDPC', 'dpc': 'DPC', 'kmeans': 'K-Means', 'fcm': 'FCM'}


def write_findings(directory, *, quality, table6, runtime, timing, ablation, iris, authors, run_id, selection_status):
    """Write current measured claims; never retain a paragraph's obsolete numbers."""
    directory = Path(directory)
    main = quality[quality.experiment_scope == 'main']
    successful = int(main.status.eq('success').sum())
    blocked = int(main.status.eq('blocked').sum())
    extra = int((quality.experiment_scope.eq('supplemental') & quality.status.eq('success')).sum())
    gdpc = quality[(quality.algorithm == 'gdpc') & quality.status.eq('success')].set_index('dataset')
    zoo, thyroid = gdpc.loc['zoo'], gdpc.loc['thyroid']
    references = table6[(table6.algorithm == 'gdpc') & table6.experiment_scope.eq('main')].set_index('dataset')
    zoo_ref = references.loc['zoo'].ari_reference
    error = abs(zoo.ari-zoo_ref)/abs(zoo_ref)*100
    quality_text = (
        f"GDPC on Zoo obtains ARI {zoo.ari:.6f} against the paper's {zoo_ref:.5f}, "
        f"an absolute relative difference of {error:.2f}\\%. New Thyroid obtains ARI {thyroid.ari:.6f} "
        f"and forms {int(thyroid.n_clusters)} clusters with {int(thyroid.n_noise)} noise points. "
        "Ecoli and Pendigits retain the documented source-shape differences. These are measured "
        "comparisons; they do not isolate the cause of paper/team differences."
    )
    author_counts = authors.drop_duplicates('dataset').author_status.value_counts().to_dict()
    author_text = 'The selected author comparison records ' + ', '.join(
        f'{count} {name.replace("_", " ")}' for name, count in sorted(author_counts.items())) + (
        '. Missing, failed and timed-out reference runs have no reported comparison score. '
        'A timeout describes the allocated budget and is not proof that a longer run cannot finish.'
    )
    means = timing.pivot(index='n_samples', columns='algorithm', values='mean')
    faster = int((means.gdpc < means.dpc).sum())
    first, last = means.iloc[0], means.iloc[-1]
    collapsed = []
    for n, rows in runtime[runtime.algorithm.eq('gdpc')].groupby('n_samples'):
        if rows.n_clusters.eq(1).all():
            collapsed.append(int(n))
    collapse_text = ('GDPC returns one cluster at all measured repeats for sample sizes ' +
                     ', '.join(f'{n:,}' for n in collapsed) + '.') if collapsed else (
                     'No tested size returns one GDPC cluster in every repeat.')
    runtime_text = (
        f"Mean GDPC fit time is {first.gdpc:.4f} s at {int(means.index[0]):,} samples and "
        f"{last.gdpc:.4f} s at {int(means.index[-1]):,}; the DPC means are {first.dpc:.4f} s "
        f"and {last.dpc:.4f} s. GDPC has lower recorded mean time at {faster}/{len(means)} sizes. "
        f"{collapse_text} Read these measurements together with the ARI, NMI and cluster counts "
        "in the table. They do not establish acceleration at matched solution quality or a "
        "hardware-independent speedup."
    )
    ablation_parts = []
    for dataset, rows in ablation.groupby('dataset', sort=False):
        by_ratio = rows.set_index('core_ratio')
        low, ref, high = [by_ratio.loc[r] for r in (.3, .7, 1.)]
        name = 'Two Moons' if dataset == 'two_moons' else 'Zoo'
        ablation_parts.append(
            f"On {name}, ARI at ratios 0.3, 0.7 and 1.0 is {low.ari:.6f}, {ref.ari:.6f} "
            f"and {high.ari:.6f}. Core counts at those settings are {int(low.n_core_groups)}, "
            f"{int(ref.n_core_groups)} and {int(high.n_core_groups)}. The five density thresholds "
            "are " + ', '.join(str(int(v)) for v in rows.sort_values('core_ratio').density_threshold) + '.'
        )
        if np.allclose(by_ratio.loc[.7, ['acc','ari','nmi','homogeneity']].to_numpy(dtype=float),
                       by_ratio.loc[.9, ['acc','ari','nmi','homogeneity']].to_numpy(dtype=float), atol=1e-12, rtol=0):
            ablation_parts.append('The four external scores agree at 0.7 and 0.9; this alone does not establish unchanged core groups or global parameter optimality.')
        if rows.homogeneity.max() > ref.homogeneity + 1e-12:
            ablation_parts.append('Homogeneity is higher at another tested ratio than at 0.7, so the sweep does not show uniform improvement of every metric.')
    iris_gdpc = iris[iris.algorithm == 'gdpc'].iloc[0]
    best = iris.loc[iris.ari.idxmax()]
    iris_text = (
        f"GDPC returns {int(iris_gdpc.n_clusters)} clusters and {int(iris_gdpc.n_noise)} noise points, "
        f"with ARI {iris_gdpc.ari:.6f}. The highest recorded ARI is {best.ari:.6f} for {NAMES[best.algorithm]}. "
        "This is one dataset, one configuration and one seed. Baselines receive the known class "
        "count while GDPC does not. Single-fit timings do not establish a reliable speed ranking, "
        "and the threshold was not adjusted after inspecting external scores."
    )
    escaped_status = selection_status.replace('_', '\\_')
    source_text = (
        f"Experiment 01 selects run \\texttt{{{run_id}}}: {successful} successful main fits, "
        f"{blocked} blocked main entries and {extra} successful supplemental fits. "
        f"Experiment 02 retains {len(runtime)} timed measurements. The ablation includes {len(ablation)} "
        f"configurations and Iris includes {len(iris)} fits. The evidence registry status is "
        f"\\texttt{{{escaped_status}}}. The validator recomputes the saved "
        "prediction metrics for 01/03/04 and checks all timing summaries. Runtime per-fit label "
        "vectors are unavailable, so its external metrics remain recorded measurements rather "
        "than independently recomputed labels."
    )
    abstract = (
        "We independently implement group density peak clustering (GDPC) and compare it with DPC, "
        "K-Means and fuzzy C-Means. The selected quality experiment contains "
        f"{successful} successful main fits, {blocked} excluded Machine entries and {extra} separate "
        f"supplemental fits. The runtime experiment has {len(runtime)} timed fits across five sample sizes. "
        f"GDPC has lower mean fit time at {faster}/{len(means)} sizes; quality and cluster counts are "
        f"reported alongside timing. A core-ratio ablation contains {len(ablation)} single-seed "
        f"configurations. On Iris, GDPC returns {int(iris_gdpc.n_clusters)} clusters and "
        f"{int(iris_gdpc.n_noise)} noise points; the baselines receive the known class count. "
        "Results remain a partial reproduction because the paper's Machine label construction "
        "and some source representations are unverified. The ablation and Iris results are fresh Colab "
        "measurements from finished online W\\&B runs. Their complete artifacts have been downloaded, "
        "and all external metrics were recomputed from saved labels and exact input matrices. "
        "Relative deviations are presented for all available Table 6 references. Differences in source "
        "dataset definitions, baseline access to the cluster count, and undocumented author decisions "
        "remain explicit. Reduced group representation and automatic center selection are useful "
        "capabilities, but neither the single-seed supplemental results nor the bounded CPU benchmark "
        "establishes a universal quality-preserving speed advantage."
    )
    content = {'findings_quality.tex': quality_text, 'findings_authors.tex': author_text,
               'findings_runtime.tex': runtime_text, 'findings_ablation.tex': '\n\n'.join(ablation_parts),
               'findings_iris.tex': iris_text, 'selected_evidence.tex': source_text,
               'abstract_results.tex': abstract,
               'findings_conclusion.tex': (
                   f"The selected evidence supports {successful} main quality fits, {len(runtime)} timed fits, "
                   f"a {len(ablation)}-configuration ablation and a {len(iris)}-method Iris comparison. "
                   f"{collapse_text} The unresolved Machine labels, dataset deviations and single-seed "
                   "supplemental designs bound these findings. The supplemental runs now have verified Colab "
                   "artifacts and online tracking. Cloud execution cannot recover undocumented author labels or "
                   "preprocessing. Scientific conclusions must follow the selected validated archives."
               )}
    for name, text in content.items():
        (directory / name).write_bytes((text + '\n').encode())
    return list(content)
