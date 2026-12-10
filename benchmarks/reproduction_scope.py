"""Validate the explicit core-scope decision without rewriting archived measurements."""
import json
from pathlib import Path, PureWindowsPath


def validate_scope(root, quality):
    """Return verified coverage and exclusion rationale for the selected quality matrix."""
    root = Path(root).resolve()
    scope = json.loads((root / 'configs/reproduction_scope.json').read_text(encoding='utf-8'))
    if scope['scope'] != 'core' or set(scope['main_excluded_datasets']) != {'machine'}:
        raise ValueError('Unexpected reproduction scope.')
    record = scope['main_excluded_datasets']['machine']
    relative = Path(record['decision_record'])
    if relative.is_absolute() or PureWindowsPath(str(relative)).drive or '..' in relative.parts:
        raise ValueError('The scope decision must remain inside the repository.')
    decision_path = (root / relative).resolve()
    if root not in decision_path.parents:
        raise ValueError('The scope decision resolves outside the repository.')
    decision = json.loads(decision_path.read_text(encoding='utf-8'))
    if (decision['status'] != 'resolved_by_documented_exclusion'
            or decision['dataset'] != 'machine' or decision['requires_user_colab_run'] is not False
            or record['requires_rerun'] is not False):
        raise ValueError('The Machine exclusion has not been resolved.')
    main = quality.loc[quality.experiment_scope.eq('main')]
    machine = main.loc[main.dataset.eq('machine')]
    eligible = main.loc[~main.dataset.eq('machine')]
    if (len(main) != 32 or len(machine) != 4 or len(eligible) != 28
            or not machine.status.eq('blocked').all() or not eligible.status.eq('success').all()
            or not machine[['acc', 'ari', 'nmi', 'homogeneity']].isna().all().all()):
        raise ValueError('Quality records contradict the declared Machine exclusion.')
    coverage = scope['main_coverage']
    if (coverage['original_main_cases'] != len(main) or coverage['eligible_main_cases'] != len(eligible)
            or coverage['verified_main_successes'] != len(eligible)
            or coverage['excluded_machine_cases'] != len(machine)
            or coverage['main_dataset_coverage'] != '7/8'
            or coverage['original_case_coverage_percent'] != 87.5):
        raise ValueError('Incorrect main-experiment coverage.')
    return {'status': decision['status'], 'scope': 'core', 'coverage': coverage,
            'decision_record': relative.as_posix(), 'requires_machine_run': False,
            'full_paper_reproduction': False}
