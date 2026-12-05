"""Scientific comparison and provenance checks for Experiment 01."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.config import load_config
from src.contracts import DatasetBundle
from src import experiment_workflows as workflow


# preserve negative, zero, absent and ambiguous paper reference semantics.
def test_comparison_reference_policies(tmp_path):
    records = [
        dict(dataset='hayes_roth', algorithm='fcm', status='success',
             ari=-0.02, nmi=0.1, homogeneity=0.2, acc=0.5),
        dict(dataset='ecoli', algorithm='fcm', status='success',
             ari=0.3, nmi=0.5, homogeneity=0.6, acc=0.5),
        dict(dataset='machine', algorithm='dpc', status='blocked', reason='unknown labels'),
    ]
    comparison = workflow.compare_performance(pd.DataFrame(records), tmp_path)
    negative = comparison[(comparison.dataset == 'hayes_roth') & (comparison.metric == 'ari')].iloc[0]
    assert negative.absolute_error == pytest.approx(abs(-0.02 + 0.01491))
    assert negative.relative_error_percent == pytest.approx(abs(-0.02 + 0.01491) / 0.01491 * 100)
    zero = comparison[(comparison.dataset == 'hayes_roth') & (comparison.metric == 'nmi')].iloc[0]
    assert zero.absolute_error == 0.1
    assert pd.isna(zero.relative_error_percent)
    acc = comparison[(comparison.dataset == 'hayes_roth') & (comparison.metric == 'acc')].iloc[0]
    assert acc.comparison_status == 'no_reference'
    assert pd.isna(acc.reference) and pd.isna(acc.relative_error_percent)
    ambiguous = comparison[(comparison.dataset == 'ecoli') & (comparison.metric == 'nmi')].iloc[0]
    assert ambiguous.raw_reference == '054486'
    assert ambiguous.comparison_status == 'ambiguous_print'
    assert pd.isna(ambiguous.absolute_error)
    blocked = comparison[comparison.dataset == 'machine']
    assert blocked.reproduced.isna().all()
    assert blocked.absolute_error.isna().all()
    assert set(blocked.reason) == {'unknown labels'}


# require exactly the Table 6 metric combinations without inventing paper ACC.
def test_complete_reference_registry():
    references = load_config('paper_references.json')['references']
    keys = [(row['dataset'], row['algorithm'], row['metric']) for row in references]
    assert len(keys) == len(set(keys)) == 96
    assert {row['metric'] for row in references} == {'ari', 'nmi', 'homogeneity'}
    assert sum(row['value'] is None for row in references) == 1


# run twice to prove archived predictions and comparisons survive later exports.
def test_seed_preprocessing_and_archived_evidence(monkeypatch, tmp_path):
    options_seen = []
    dataset = DatasetBundle('zoo', np.array([[0.0], [0.01], [1.0], [1.01]]),
                            np.array([0, 0, 1, 1]),
                            {'dataset_fingerprint': 'fixed', 'paper_match_status': 'test',
                             'observed_shape': {'n_samples': 4, 'n_features': 1, 'n_classes': 2}})

    # record loader options so the manifest cannot silently disagree with X.
    def load_test_dataset(name, **options):
        options_seen.append(options)
        return dataset

    monkeypatch.setattr(workflow, 'load_dataset', load_test_dataset)
    config = {'datasets': ['zoo'], 'algorithms': ['dpc', 'kmeans', 'fcm', 'gdpc'],
              'preprocessing': 'none', 'random_state': 7}
    first = workflow.run_experiment('01', output_dir=tmp_path, configuration=config)
    assert set(first.seed) == {7}
    assert options_seen == [{'preprocessing': 'none'}]
    run_id = first.run_id.iloc[0]
    archive = tmp_path / 'runs' / run_id
    previous_comparison = (archive / 'clustering_comparison.csv').read_bytes()
    manifest = json.loads((archive / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['source_sha256']['src/dpc.py']
    assert manifest['models']['zoo/gdpc']['known_k'] is None
    assert manifest['models']['zoo/dpc']['known_k'] == 2
    for record in first.to_dict('records'):
        prediction = json.loads((tmp_path / record['prediction_ref']).read_text(encoding='utf-8'))
        assert len(prediction['labels']) == 4
        assert prediction['dataset_fingerprint'] == 'fixed'
    second = workflow.run_experiment('01', output_dir=tmp_path, configuration=config)
    assert first.run_id.iloc[0] != second.run_id.iloc[0]
    assert (archive / 'clustering_comparison.csv').read_bytes() == previous_comparison
    assert (archive / 'table6_comparison.csv').is_file()
    assert (archive / 'figures' / 'quality_comparison.png').is_file()
    assert (archive / 'figures' / 'paper_comparison.png').is_file()


# preserve blocked dataset reasons in both the table and archived manifest.
def test_blocked_dataset_audit(monkeypatch, tmp_path):
    # simulate a missing labeled dataset without using a network connection.
    def unavailable(name, **options):
        raise ValueError('Unverified dataset identity')

    monkeypatch.setattr(workflow, 'load_dataset', unavailable)
    config = {'datasets': ['machine'], 'algorithms': ['dpc']}
    frame = workflow.run_experiment('01', allow_partial=True, output_dir=tmp_path, configuration=config)
    archive = tmp_path / 'runs' / frame.run_id.iloc[0]
    audit = pd.read_csv(archive / 'dataset_audit.csv')
    assert audit.status.tolist() == ['blocked']
    assert audit.shape_evidence.tolist() == ['registry_only']
    assert 'Unverified' in audit.reason.iloc[0]
    summary = json.loads((archive / 'summary.json').read_text(encoding='utf-8'))
    assert summary['full_reproduction'] is False
    assert summary['blocked'] == 1
    assert 'runtime_seconds' not in frame


# preserve Letter's identity when comparing the separate hypothesis to Table 6.
def test_hypothesis_reference_identity(tmp_path):
    frame = pd.DataFrame([dict(dataset='letter', reference_dataset='pendigits',
        algorithm='gdpc', status='success', acc=0.2, ari=0.3, nmi=0.4, homogeneity=0.5,
        paper_match_status='hypothesis_validation', experiment_scope='supplemental')])
    comparison = workflow.compare_performance(frame,tmp_path)
    assert set(comparison.dataset)=={'letter'}
    assert set(comparison.reference_dataset)=={'pendigits'}
    assert comparison.loc[comparison.metric=='ari','reference'].iloc[0] == 0.50352


# never compare author scores measured on a different version of a dataset.
def test_author_fingerprint_guard(tmp_path):
    from src.performance import compare_author_results
    path=tmp_path/'zoo.json'
    path.write_text(json.dumps({'status':'success','dataset_fingerprint':'wrong','ari':1}),encoding='utf-8')
    frame=pd.DataFrame([dict(dataset='zoo',algorithm='gdpc',status='success',
        dataset_fingerprint='expected',ari=0.5,nmi=0.5,homogeneity=0.5,acc=0.5)])
    table=compare_author_results(frame,str(tmp_path))
    assert set(table.author_status)=={'fingerprint_mismatch'}
    assert table.author_code.isna().all()
    assert table.team_author_absolute_error.isna().all()
