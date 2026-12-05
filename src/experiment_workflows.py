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


def run_experiment(experiment_id,*,allow_partial=False,mode='disabled',output_dir=None,configuration=None):
    """Execute experiment 01 or 02 and preserve missing/error status records."""
    config=configuration if configuration is not None else get_experiment_config(experiment_id)
    if experiment_id not in ('01','02'):
        raise ValueError('Only experiments 01 and 02 are owned by this workflow.')
    output=Path(output_dir or RESULTS_DIR)
    output.mkdir(parents=True,exist_ok=True)
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
    environment=environment_info()
    import os, psutil
    from threadpoolctl import threadpool_info
    environment.update(cpu_count=os.cpu_count(),ram_bytes=psutil.virtual_memory().total,threadpools=threadpool_info())
    datasets={}; errors={}
    for name in config['datasets']:
        try:
            if experiment_id=='01': datasets[name]=load_dataset(name)
        except (ValueError,OSError) as exc: errors[name]=str(exc)
    for name in config['algorithms']: preflight_model(name)
    if errors and not allow_partial:
        raise ValueError(f'Full experiment blocked: {errors}')
    if experiment_id=='02':
        if config['noise'] is None or not np.isfinite(config['dc']) or config['dc']<=0 or config['repeats']<2:
            raise ValueError('Invalid benchmark settings.')
    records=[]
    warmup_records=[]
    manifest={'run_id':run_id,'experiment_id':experiment_id,'config':config,'environment':environment,'datasets':{},'tracking_mode':mode}
    with tracking_run(f'experiment-{experiment_id}-{run_id}',config,mode=mode) as run:
        cases=config['datasets'] if experiment_id=='01' else config['sample_sizes']
        for case in cases:
            dataset_name=case if experiment_id=='01' else 'two_moons'
            if dataset_name in errors:
                for algorithm in config['algorithms']:
                    records.append(dict(run_id=run_id,experiment_id=experiment_id,dataset=dataset_name,algorithm=algorithm,status='blocked',reason=errors[dataset_name]))
                continue
            data=datasets[case] if experiment_id=='01' else load_dataset('two_moons',n_samples=case,noise=config['noise'],random_state=config['random_state'],shuffle=config['shuffle'])
            manifest['datasets'][str(case)]=data.metadata
            dc=get_dataset_config(case)['paper_gdpc_dc'] if experiment_id=='01' else config['dc']
            k=len(np.unique(data.y))
            repeats=1 if experiment_id=='01' else config['repeats']
            warmup=0 if experiment_id=='01' else config['warmup']
            for repetition in range(-warmup,repeats):
                algorithms=config['algorithms'] if repetition%2==0 else list(reversed(config['algorithms']))
                for algorithm in algorithms:
                    record=dict(run_id=run_id,experiment_id=experiment_id,dataset=dataset_name,algorithm=algorithm,seed=42,repeat=repetition,n_samples=len(data.X),dataset_fingerprint=data.metadata['dataset_fingerprint'],paper_match_status=data.metadata['paper_match_status'],config_ref=f'manifests/{run_id}.json')
                    try:
                        result=run_clustering(create_model(algorithm,dc,k,seed=config.get('random_state',42),options=config.get('baselines',{}).get(algorithm,{}) if algorithm in ('kmeans','fcm') else {}),data)
                        result.pop('algorithm')
                        record.update(result,status='success',reason='')
                        if repetition>=0: log_metrics(run,{k:v for k,v in result.items() if isinstance(v,(int,float))})
                    except Exception as exc:
                        record.update(status='error',reason=f'{type(exc).__name__}: {exc}')
                    if repetition>=0: records.append(record)
                    else: warmup_records.append(record)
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


def compare_performance(frame,output_dir=None):
    """Join measured rows to independently recorded paper references."""
    from .config import load_config
    from .metrics import relative_error
    references=load_config('paper_references.json')['references']
    lookup={(r['dataset'],r['algorithm'],r['metric']):r for r in references}
    rows=[]
    for record in frame.to_dict('records'):
        for metric in ['acc','ari','nmi','homogeneity']:
            ref=lookup.get((record['dataset'],record['algorithm'],metric))
            measured=record.get(metric)
            value=ref['value'] if ref else None
            status=record['status'] if record['status']!='success' else 'no_reference' if ref is None else ref['status']
            valid=record['status']=='success' and value is not None
            rows.append(dict(dataset=record['dataset'],algorithm=record['algorithm'],metric=metric,
                reproduced=measured if record['status']=='success' else None,
                reference=value,raw_reference=ref['raw_text'] if ref else None,
                absolute_error=abs(measured-value) if valid else None,
                relative_error_percent=relative_error(measured,value) if valid else None,
                comparison_status=status,source=ref['source'] if ref else None))
    result=pd.DataFrame(rows)
    result.to_csv(Path(output_dir or RESULTS_DIR)/'clustering_comparison.csv',index=False)
    return result
