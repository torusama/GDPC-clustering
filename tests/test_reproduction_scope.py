"""A documented exclusion must never fabricate results or inflate coverage."""
import json
from pathlib import Path
import shutil

import pandas as pd
import pytest

from benchmarks.reproduction_scope import validate_scope


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def scope_fixture(tmp_path):
    config = json.loads((ROOT / 'configs/reproduction_scope.json').read_text())
    (tmp_path / 'configs').mkdir()
    (tmp_path / 'configs/reproduction_scope.json').write_text(json.dumps(config))
    relative = config['main_excluded_datasets']['machine']['decision_record']
    destination = tmp_path / relative
    destination.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / relative, destination)
    selected = json.loads((ROOT / 'configs/report_evidence.json').read_text())
    quality = pd.read_csv(ROOT / selected['selected']['01'] / 'clustering_performance.csv')
    return tmp_path, quality, config


def test_scope_is_resolved_without_claiming_full_reproduction(scope_fixture):
    root, frame, _ = scope_fixture
    result = validate_scope(root, frame)
    assert result['requires_machine_run'] is False
    assert result['coverage']['main_dataset_coverage'] == '7/8'
    assert result['full_paper_reproduction'] is False


def test_machine_scores_cannot_be_inserted_into_the_main_table(scope_fixture):
    root, frame, _ = scope_fixture
    frame.loc[frame.dataset.eq('machine'), 'ari'] = .5
    with pytest.raises(ValueError, match='contradict'):
        validate_scope(root, frame)


def test_main_coverage_cannot_count_supplemental_cases(scope_fixture):
    root, frame, config = scope_fixture
    config['main_coverage']['verified_main_successes'] = 36
    (root / 'configs/reproduction_scope.json').write_text(json.dumps(config))
    with pytest.raises(ValueError, match='coverage'):
        validate_scope(root, frame)
