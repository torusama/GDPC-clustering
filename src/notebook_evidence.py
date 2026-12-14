"""Preserve measurement source and publish evidence to its existing W&B run."""


def capture_measurement_source(output, project_root, *, notebook_name, config):
    """Freeze source before fitting, rejecting an existing snapshot."""
    import hashlib
    import json
    from pathlib import Path

    root = Path(project_root).resolve()
    destination = Path(output) / 'source'
    paths = sorted(root.glob('src/*.py')) + sorted(root.glob('configs/*.json'))
    paths += [root / 'requirements-colab.txt', root / 'pyproject.toml',
              root / 'notebooks' / notebook_name]
    contents = {}
    for path in paths:
        if not path.is_file() or path.is_symlink():
            raise ValueError(f'Missing or unsafe measurement source: {path}')
        content = path.read_bytes()
        if path.suffix == '.ipynb':
            notebook = json.loads(content)
            for cell in notebook['cells']:
                if cell['cell_type'] == 'code':
                    cell['outputs'], cell['execution_count'] = [], None
            content = (json.dumps(notebook, ensure_ascii=False, indent=1) + '\n').encode()
        contents[path.relative_to(root).as_posix()] = content
    destination.mkdir(exist_ok=False)
    hashes = {}
    for name, content in contents.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        hashes[name] = hashlib.sha256(content).hexdigest()
    (destination / 'snapshot.json').write_text(json.dumps(
        {'version': 1, 'source_sha256': hashes, 'config': config}, indent=2) + '\n')
    return hashes


def verify_measurement_source(output, manifest):
    """Verify the frozen snapshot; never reconstruct missing provenance."""
    import hashlib
    import json
    from pathlib import Path, PureWindowsPath

    root = (Path(output) / 'source').resolve()
    index = root / 'snapshot.json'
    if not index.is_file() or index.is_symlink():
        raise ValueError('Measurement source snapshot is unavailable; legacy evidence cannot be republished by this workflow.')
    snapshot = json.loads(index.read_text(encoding='utf-8'))
    hashes = snapshot.get('source_sha256')
    if (snapshot.get('version') != 1 or not hashes
            or hashes != manifest.get('source_sha256')
            or snapshot.get('config') != manifest.get('config')):
        raise ValueError('Measurement source snapshot disagrees with the manifest.')
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if actual != set(hashes) | {'snapshot.json'}:
        raise ValueError('Measurement source snapshot has missing or unexpected files.')
    for name, digest in hashes.items():
        path = root / name
        if (Path(name).is_absolute() or PureWindowsPath(name).drive or '..' in Path(name).parts
                or any(p.is_symlink() for p in [path, *path.parents] if p != root.parent)
                or not path.resolve().is_relative_to(root)
                or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
            raise ValueError(f'Measurement source snapshot integrity failed: {name}')


def publish_notebook_evidence(output, frame, *, project_root, notebook_name,
                              project, entity, publisher_source):
    import json
    import os
    from pathlib import Path
    from zipfile import ZipFile, ZIP_DEFLATED

    output, project_root = Path(output).resolve(), Path(project_root).resolve()
    manifest = json.loads((output / 'manifest.json').read_text(encoding='utf-8'))
    if manifest.get('status') != 'complete' or manifest.get('tracking_mode') != 'online':
        raise ValueError('Publish only a complete online experiment.')
    run_id = manifest.get('tracking_run_id')
    if not run_id:
        raise ValueError('The measurement has no W&B run ID.')
    verify_measurement_source(output, manifest)
    experiment_id = manifest['experiment_id']
    required = (['ablation_study.csv', 'ablation_study.png', 'ablation_runtime.png', 'ablation_delta.png']
                if experiment_id == '03' else
                ['new_dataset.csv', 'new_dataset_comparison.png', 'iris_runtime.png', 'iris_pca_comparison.png'])
    required += ['analysis.md', 'notebook_run.json']
    for name in required:
        if not (output / name).is_file():
            raise FileNotFoundError(f'Missing final notebook evidence: {name}')
    if not list((output / 'predictions').glob('*.json')) or not list((output / 'inputs').glob('*.npz')):
        raise FileNotFoundError('Prediction labels and exact input matrices are required.')

    # Delivery tooling is recorded separately from the frozen measurement source.
    publisher_file = output / 'delivery/publisher.py'
    publisher_file.parent.mkdir(exist_ok=True)
    publisher_file.write_text(publisher_source, encoding='utf-8')

    zip_path = output.with_suffix('.zip')
    # A failed upload can be retried from this cell without fitting again.
    with ZipFile(zip_path, 'w', ZIP_DEFLATED) as bundle:
        for path in sorted(output.rglob('*')):
            if path.is_file():
                if path.is_symlink() or path.name.startswith('.env'):
                    raise ValueError('Unexpected file in experiment evidence.')
                bundle.write(path, str(Path('experiment') / path.relative_to(output)))
    receipt_path = output.with_suffix('.wandb-upload.json')
    receipt = {'run_id': run_id, 'experiment_id': experiment_id, 'status': 'uploading'}
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    run = None
    try:
        import wandb
        run = wandb.init(project=project, entity=entity or None, id=run_id,
                         resume='must', mode='online', dir=os.environ.get('WANDB_DIR'))
        run.log({'validated_results': wandb.Table(dataframe=frame)})
        for path in sorted(output.glob('*.png')):
            run.log({'figures/' + path.stem: wandb.Image(str(path))})
        metrics = ('acc', 'ari', 'nmi', 'homogeneity', 'runtime_seconds',
                   'n_clusters', 'n_noise', 'n_core_groups', 'n_boundary_groups', 'density_threshold')
        for record in frame.to_dict(orient='records'):
            prefix = (f"{record['dataset']}/ratio_{record['core_ratio']:g}" if experiment_id == '03'
                      else f"iris/{record['algorithm']}")
            for metric in metrics:
                value = record.get(metric)
                if value is not None and value == value:
                    run.summary[prefix + '/' + metric] = float(value)
        run.summary['notebook_validation'] = 'passed'
        run.summary['measurement_platform'] = 'Google Colab'
        artifact = wandb.Artifact(f'experiment-{experiment_id}-{output.name}-complete', type='experiment-evidence')
        artifact.add_dir(str(output))
        artifact.add_file(str(zip_path), name='experiment.zip')
        logged = run.log_artifact(artifact)
        logged.wait(timeout=120)
        receipt.update(status='uploaded', run_url=run.url, artifact=logged.qualified_name)
        run.finish()
        run = None
    except Exception:
        receipt['status'] = 'failed'
        raise
    finally:
        try:
            if run is not None:
                run.finish(exit_code=1)
        finally:
            receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print('W&B:', receipt['run_url'])
    print('Artifact:', receipt['artifact'])
    print('ZIP:', zip_path)
    return receipt
