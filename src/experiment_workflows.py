"""Batch workflows with measured records, explicit blockers and manifests."""
from datetime import datetime,timezone
from pathlib import Path
import json
import numpy as np
import pandas as pd
from .config import get_experiment_config,get_dataset_config,RESULTS_DIR,FIGURES_DIR
from .data import load_dataset
from .gdpc import GDPC
from .dpc import DPC
from .kmeans import KMeansClusterer
from .fcm import FCM
from .experiments import run_clustering
from .utils import environment_info,write_json
from .tracking import tracking_run,log_metrics


def create_model(name,dc,k,seed=42,core_ratio=.7,options=None):
    """Build a fresh model with declared baseline defaults."""
    options=options or {}
    return {'gdpc':lambda:GDPC(dc,core_ratio),'dpc':lambda:DPC(dc,k),
            'kmeans':lambda:KMeansClusterer(k,seed,**options),'fcm':lambda:FCM(k,random_state=seed,**options)}[name]()


def preflight_model(name):
    """Exercise an estimator contract outside any timed measurement."""
    return create_model(name,.1,2).fit_predict(np.array([[0.],[.01],[1.],[1.01]]))


# run the configured algorithms on shared data and preserve measured artifacts.
def run_experiment(experiment_id,*,allow_partial=False,mode='disabled',output_dir=None,configuration=None):
    """Execute experiment 01 or 02 and preserve missing/error status records."""
    config=configuration if configuration is not None else get_experiment_config(experiment_id)
    if experiment_id not in ('01','02'):
        raise ValueError('Only experiments 01 and 02 are owned by this workflow.')
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    if experiment_id == '01' and output_dir is None:
        output_dir = RESULTS_DIR / 'experiment01' / run_id
    output=Path(output_dir or RESULTS_DIR)
    output.mkdir(parents=True,exist_ok=True)
    archive_dir = output / 'runs' / run_id
    archive_dir.mkdir(parents=True, exist_ok=True)
    environment=environment_info()
    import os, psutil
    from threadpoolctl import threadpool_info
    environment.update(cpu_count=os.cpu_count(),ram_bytes=psutil.virtual_memory().total,threadpools=threadpool_info())
    datasets={}; errors={}
    dataset_names = config['datasets'] + config.get('supplemental_datasets', [])
    for name in dataset_names:
        try:
            if experiment_id=='01':
                options = dict(config.get('dataset_options', {}))
                options['preprocessing'] = config.get('preprocessing', 'minmax')
                datasets[name] = load_dataset(name, **options)
        except (ValueError,OSError) as exc: errors[name]=str(exc)
    for name in config['algorithms']: preflight_model(name)
    if errors and not allow_partial:
        raise ValueError(f'Full experiment blocked: {errors}')
    if experiment_id=='02':
        if config['noise'] is None or not np.isfinite(config['dc']) or config['dc']<=0 or config['repeats']<2:
            raise ValueError('Invalid benchmark settings.')
    records=[]
    warmup_records=[]
    manifest={'run_id':run_id,'experiment_id':experiment_id,'config':config,'environment':environment,'datasets':{},'tracking_mode':mode,
              'dataset_errors': errors, 'models': {}, 'output_directory': str(output.resolve())}
    if experiment_id == '01':
        from .performance import source_hashes
        manifest['source_sha256'] = source_hashes()
    with tracking_run(f'experiment-{experiment_id}-{run_id}',config,mode=mode) as run:
        cases=dataset_names if experiment_id=='01' else config['sample_sizes']
        for case in cases:
            dataset_name=case if experiment_id=='01' else 'two_moons'
            if dataset_name in errors:
                for algorithm in config['algorithms']:
                    records.append(dict(run_id=run_id,experiment_id=experiment_id,dataset=dataset_name,algorithm=algorithm,status='blocked',reason=errors[dataset_name],
                        experiment_scope='main' if dataset_name in config['datasets'] else 'supplemental'))
                continue
            data=datasets[case] if experiment_id=='01' else load_dataset('two_moons',n_samples=case,noise=config['noise'],random_state=config['random_state'],shuffle=config['shuffle'])
            manifest['datasets'][str(case)]=data.metadata
            dc=get_dataset_config(case)['paper_gdpc_dc'] if experiment_id=='01' else config['dc']
            if data.y is None:
                raise ValueError(f'{dataset_name} has no classification labels for this experiment.')
            k=len(np.unique(data.y))
            repeats=1 if experiment_id=='01' else config['repeats']
            warmup=0 if experiment_id=='01' else config['warmup']
            for repetition in range(-warmup,repeats):
                algorithms=config['algorithms'] if repetition%2==0 else list(reversed(config['algorithms']))
                for algorithm in algorithms:
                    seed = config.get('random_state', 42)
                    record=dict(run_id=run_id,experiment_id=experiment_id,dataset=dataset_name,algorithm=algorithm,seed=seed,repeat=repetition,n_samples=len(data.X),dataset_fingerprint=data.metadata['dataset_fingerprint'],paper_match_status=data.metadata['paper_match_status'],config_ref=f'manifests/{run_id}.json')
                    if experiment_id == '01':
                        dataset_config = get_dataset_config(dataset_name)
                        record['experiment_scope'] = 'main' if dataset_name in config['datasets'] else 'supplemental'
                        record['reference_dataset'] = dataset_config.get('reference_dataset', dataset_name)
                        record['comparison_scope'] = 'reference_only_unconfirmed_preprocessing'
                        record['implementation'] = 'team'
                        record['full_distance_matrix_bytes'] = len(data.X) ** 2 * 8
                        record['available_ram_before_fit'] = psutil.virtual_memory().available
                    try:
                        model = create_model(algorithm, dc, k, seed=seed,
                            core_ratio=config.get('gdpc_core_ratio', .7),
                            options=config.get('baselines',{}).get(algorithm,{}) if algorithm in ('kmeans','fcm') else {})
                        result=run_clustering(model,data)
                        result.pop('algorithm')
                        record.update(result,status='success',reason='')
                        if experiment_id == '01':
                            record.update(n_features=data.X.shape[1], n_classes=k,
                                          dc=dc if algorithm in ('gdpc', 'dpc') else None)
                            prediction_path = archive_dir / 'predictions' / f'{dataset_name}_{algorithm}.json'
                            write_json(prediction_path, {'labels': model.result_.labels.tolist(),
                                'centers': model.result_.centers.tolist(), 'metadata': model.result_.metadata,
                                'dataset_fingerprint': data.metadata['dataset_fingerprint']})
                            record['prediction_ref'] = str(prediction_path.relative_to(output))
                            manifest['models'][f'{dataset_name}/{algorithm}'] = {
                                'prediction_ref': record['prediction_ref'], 'known_k': None if algorithm == 'gdpc' else k}
                        if repetition>=0: log_metrics(run,{k:v for k,v in result.items() if isinstance(v,(int,float))})
                        if experiment_id == '01' and len(data.X) >= 2000:
                            print(f'{dataset_name}/{algorithm}: {result["runtime_seconds"]:.3f}s, clusters={result["n_clusters"]}', flush=True)
                    except Exception as exc:
                        record.update(status='error',reason=f'{type(exc).__name__}: {exc}')
                    if repetition>=0: records.append(record)
                    else: warmup_records.append(record)
        if experiment_id == '01':
            from .performance import export_performance
            measured = pd.DataFrame(records)
            comparison = compare_performance(measured, archive_dir)
            artifacts = export_performance(measured, comparison, manifest, archive_dir)
            from .performance import compare_author_results
            author_comparison = compare_author_results(measured, config.get('author_reference_directory'))
            author_comparison.to_csv(archive_dir / 'author_comparison.csv', index=False)
            artifacts.append('author_comparison.csv')
            manifest['artifacts'] = artifacts
            if run is not None:
                import wandb
                run.log({'paper_comparison': wandb.Table(dataframe=comparison)})
                artifact = wandb.Artifact(f'experiment-01-tables-{run_id}', type='experiment-evidence')
                for filename in artifacts:
                    artifact.add_file(str(archive_dir / filename), name=filename)
                for prediction in (archive_dir / 'predictions').glob('*.json'):
                    artifact.add_file(str(prediction), name='predictions/' + prediction.name)
                for filename in ['quality_comparison.png', 'paper_comparison.png']:
                    run.log({filename: wandb.Image(str(archive_dir / 'figures' / filename))})
                run.log_artifact(artifact)
        if run is not None:
            import wandb
            run.log({'measured_records': wandb.Table(dataframe=pd.DataFrame(records))})
            manifest['tracking_run_id']=run.id
            artifact_path=output/'manifests'/f'{run_id}.json'
            write_json(artifact_path,manifest)
            artifact=wandb.Artifact(f'experiment-{experiment_id}-{run_id}',type='experiment-evidence')
            artifact.add_file(str(artifact_path))
            run.log_artifact(artifact)
            import matplotlib.pyplot as plt
            measured=pd.DataFrame(records)
            successful=measured[measured.status=='success']
            if len(successful):
                fig,ax=plt.subplots()
                if experiment_id=='02':
                    for algorithm,rows in successful.groupby('algorithm'):
                        means=rows.groupby('n_samples').runtime_seconds.mean()
                        ax.plot(means.index,means.values,marker='o',label=algorithm)
                    ax.set(xlabel='Samples',ylabel='Fit seconds')
                else:
                    successful.pivot(index='dataset',columns='algorithm',values='ari').plot.bar(ax=ax)
                    ax.set_ylabel('ARI')
                ax.legend()
                run.log({'measured_figure':wandb.Image(fig)})
                plt.close(fig)
            if mode=='online': manifest['tracking_url']=run.url
    manifest['warmup_records']=warmup_records
    frame=pd.DataFrame(records)
    stem='clustering_performance' if experiment_id=='01' else 'runtime_runs'
    frame.to_csv(output/f'{stem}.csv',index=False)
    archive_dir=output/'runs'/run_id
    archive_dir.mkdir(parents=True,exist_ok=True)
    frame.to_csv(archive_dir/f'{stem}.csv',index=False)
    write_json(output/'manifests'/f'{run_id}.json',manifest)
    write_json(archive_dir / 'manifest.json', manifest)
    if experiment_id=='02':
        summaries=[]
        for algorithm in config['algorithms']:
            for size in config['sample_sizes']:
                subset=frame[(frame.algorithm==algorithm)&(frame.n_samples==size)&(frame.status=='success')]
                values=subset['runtime_seconds'] if 'runtime_seconds' in subset else pd.Series(dtype=float)
                summaries.append(dict(algorithm=algorithm,n_samples=size,mean=values.mean(),std=values.std(ddof=1),count=len(values),n_requested=config['repeats'],complete=len(values)==config['repeats']))
        aggregate=pd.DataFrame(summaries)
        aggregate.to_csv(output/'runtime_comparison.csv',index=False)
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots()
        for algorithm,rows in aggregate.groupby('algorithm'):
            ax.errorbar(rows.n_samples,rows['mean'],yerr=rows['std'],label=algorithm,marker='o',capsize=3)
        ax.set(xlabel='Samples',ylabel='Fit time (seconds)',title='Two Moons runtime (mean ± sample std)');ax.legend()
        figures=FIGURES_DIR if output_dir is None else output/'figures'
        figures.mkdir(parents=True,exist_ok=True)
        fig.savefig(figures/'runtime_comparison.png',dpi=160,bbox_inches='tight');plt.close(fig)
    if experiment_id=="01":
        compare_performance(frame, output)
    return frame


# compare only measured values with unambiguous numbers in Table 6.
def compare_performance(frame,output_dir=None):
    """Join measured rows to independently recorded paper references."""
    from .config import load_config
    from .metrics import relative_error
    references=load_config('paper_references.json')['references']
    lookup={(r['dataset'],r['algorithm'],r['metric']):r for r in references}
    rows=[]
    for record in frame.to_dict('records'):
        for metric in ['acc','ari','nmi','homogeneity']:
            reference_dataset = record.get('reference_dataset', record['dataset'])
            if not isinstance(reference_dataset, str):
                reference_dataset = record['dataset']
            ref=lookup.get((reference_dataset,record['algorithm'],metric))
            measured=record.get(metric)
            value=ref['value'] if ref else None
            status=record['status'] if record['status']!='success' else 'no_reference' if ref is None else ref['status']
            valid=record['status']=='success' and value is not None and ref['status']=='confirmed'
            rows.append(dict(run_id=record.get('run_id'), dataset=record['dataset'],algorithm=record['algorithm'],metric=metric,
                reproduced=measured if record['status']=='success' else None,
                reference=value,raw_reference=ref['raw_text'] if ref else None,
                absolute_error=abs(measured-value) if valid else None,
                relative_error_percent=relative_error(measured,value) if valid else None,
                comparison_status=status,source=ref['source'] if ref else None,
                page=ref.get('page') if ref else None, reason=record.get('reason', ''),
                reference_dataset=reference_dataset,
                comparison_scope=record.get('comparison_scope', 'reference_only'),
                experiment_scope=record.get('experiment_scope', 'main'),
                paper_match_status=record.get('paper_match_status', 'unresolved')))
    result=pd.DataFrame(rows)
    output = Path(output_dir or RESULTS_DIR)
    output.mkdir(parents=True, exist_ok=True)
    result.to_csv(output/'clustering_comparison.csv',index=False)
    return result
