"""Record the final Machine exclusion decision from pinned primary-source evidence."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pandas as pd
import requests

from benchmarks.machine_evidence import verify_machine


ROOT = Path(__file__).resolve().parents[1]


def main():
    destination = ROOT / 'results/machine_reconstruction/scope_decision_20261210'
    destination.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    repository = session.get('https://api.github.com/repos/yongbiaoLi/GDPC', timeout=30)
    repository.raise_for_status()
    branch = repository.json()['default_branch']
    response = session.get('https://api.github.com/repos/yongbiaoLi/GDPC/git/trees/' + branch,
                           params={'recursive': 1}, timeout=30)
    response.raise_for_status()
    tree = response.json()
    if tree.get('truncated'):
        raise ValueError('Incomplete author repository tree.')
    (destination / 'author_repository_tree.json').write_text(json.dumps(tree, indent=2) + '\n')
    names_url = 'https://archive.ics.uci.edu/ml/machine-learning-databases/cpu-performance/machine.names'
    response = session.get(names_url, timeout=30)
    response.raise_for_status()
    names = response.content
    if b'PRP) is continuously valued' not in names:
        raise ValueError('The source no longer supports the regression-target finding.')
    (destination / 'machine.names').write_bytes(names)
    archived = ROOT / 'results/machine_reconstruction/prp-uci-ranges-20261204'
    verification = verify_machine(archived)
    results = pd.read_csv(archived / 'results.csv')
    gdpc = results.loc[(results.dimensions == 7) & (results.algorithm == 'gdpc')].iloc[0]
    decision = {
        'status': 'resolved_by_documented_exclusion',
        'decided_at_utc': datetime.now(timezone.utc).isoformat(),
        'reproduction_scope': 'core',
        'dataset': 'machine',
        'decision': 'Exclude Machine from the labeled main reproduction. Do not request another label-based run.',
        'reason': 'The paper reports 209 samples, 7 dimensions and 8 clusters but does not provide the target-label vector or mapping. UCI supplies a continuous regression target. The current public author repository supplies code and synthetic data, not the processed Machine labels.',
        'paper_pages': [7, 9, 12, 13],
        'sources': {
            'paper': {'path': 'paper/paper.pdf', 'sha256': hashlib.sha256((ROOT / 'paper/paper.pdf').read_bytes()).hexdigest()},
            'uci': {'url': names_url, 'sha256': hashlib.sha256(names).hexdigest()},
            'author_repository': {'url': 'https://github.com/yongbiaoLi/GDPC',
                                  'tree_sha': tree['sha'], 'paths': [item['path'] for item in tree['tree']]},
        },
        'investigated_alternative': {
            'archive': archived.relative_to(ROOT).as_posix(),
            'label_rule': 'Eight PRP histogram intervals listed by UCI',
            'feature_variants': ['six hardware features', 'six hardware features plus ERP'],
            'verification': verification,
            'gdpc_7d': {key: float(gdpc[key]) for key in ('acc', 'ari', 'nmi', 'homogeneity')},
            'paper_label_equivalence': 'not established',
            'interpretation': 'A source-defined exploratory partition only. Metric disagreement cannot identify the missing paper labels. ERP can act as a performance proxy.',
        },
        'coverage': {'original_main_cases': 32, 'eligible_main_cases': 28,
                     'verified_main_successes': 28, 'excluded_machine_cases': 4,
                     'main_dataset_coverage': '7/8', 'original_case_coverage_percent': 87.5,
                     'separate_supplemental_cases': 8},
        'reporting_policy': ['Keep the four original blocked rows in immutable measurement archives.',
                             'Present them as not evaluated under the documented scope decision.',
                             'Do not calculate Machine paper-relative errors or include it in aggregate method rankings.',
                             'Use Table 6 quality comparison, Figure 9 runtime experiment, ablation and Iris as the declared core scope.',
                             'Do not claim full reproduction or infer class labels from desired metric values.'],
        'reopen_only_if': 'The original processed target-label vector or an explicit author label construction becomes available.',
        'requires_user_colab_run': False,
    }
    (destination / 'decision.json').write_text(json.dumps(decision, indent=2) + '\n', encoding='utf-8')
    scope = {'scope': 'core', 'main_excluded_datasets': {'machine': {
        'status': decision['status'], 'decision_record': (destination / 'decision.json').relative_to(ROOT).as_posix(),
        'reason': 'Missing paper classification target for an official regression dataset',
        'requires_rerun': False}}, 'main_coverage': decision['coverage']}
    (ROOT / 'configs/reproduction_scope.json').write_text(json.dumps(scope, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': decision['status'], 'coverage': decision['coverage'], 'author_tree': tree['sha']}, indent=2))


if __name__ == '__main__':
    main()
