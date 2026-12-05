"""Verify the final review includes the optional Machine evidence without fits."""

import json
from types import SimpleNamespace

import pytest

from benchmarks import finish_author_review


def prepare(tmp_path, monkeypatch, verified=False):
    monkeypatch.chdir(tmp_path)
    authors = tmp_path/'authors'
    authors.mkdir()
    for name in ('segment', 'segment19', 'pendigits', 'letter'):
        (authors/(name+'.json')).write_text(json.dumps({'status': 'success'}))
    machine = tmp_path/'machine'
    machine.mkdir()
    (machine/'manifest.json').write_text(json.dumps({
        'status': 'complete', 'paper_label_rule_verified': verified}))
    output = tmp_path/'review'
    monkeypatch.setattr('sys.argv', ['finish_author_review', '--authors', str(authors),
        '--team-archive', str(tmp_path/'team'), '--output', str(output), '--machine-review', str(machine)])
    return authors, output, machine


def test_finalizer_attaches_hypothesis_and_reuses_measured_archive(tmp_path, monkeypatch):
    authors, output, machine = prepare(tmp_path, monkeypatch)
    calls = []

    def run(command, **kwargs):
        calls.append((command, kwargs['env']))
        return SimpleNamespace(returncode=0, stdout='ok', stderr='')

    monkeypatch.setattr(finish_author_review.subprocess, 'run', run)
    finish_author_review.main()
    assert len(calls) == 3
    assert calls[-1][0][-2:] == ['--machine-review', str(machine.resolve())]
    assert all(environment['GDPC_REUSE_ARCHIVE'] == str(output.resolve()) for _, environment in calls)
    assert calls[1][0][4:7] == ['marimo', 'export', 'session']
    status = json.loads((authors/'review_pipeline.json').read_text())
    assert status['status'] == 'complete' and status['team_fits_rerun'] == 0


def test_finalizer_rejects_mislabeled_machine_provenance_before_any_subprocess(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch, verified=True)

    def unexpected(*args, **kwargs):
        raise AssertionError('No report stage should run before validating the appendix.')

    monkeypatch.setattr(finish_author_review.subprocess, 'run', unexpected)
    with pytest.raises(ValueError, match='unconfirmed reconstruction hypothesis'):
        finish_author_review.main()
