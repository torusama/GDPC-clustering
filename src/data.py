"""Official-source dataset loading with explicit provenance and cache validation."""
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from sklearn.datasets import make_moons, load_iris
from .contracts import DatasetBundle
from .config import get_dataset_config, DATA_DIR

SOURCES={
'zoo':('https://archive.ics.uci.edu/ml/machine-learning-databases/zoo/zoo.data',','),
 'thyroid':('https://archive.ics.uci.edu/ml/machine-learning-databases/thyroid-disease/new-thyroid.data',','),
 'hayes_roth':('https://archive.ics.uci.edu/ml/machine-learning-databases/hayes-roth/hayes-roth.data',','),
 'sobar_72':('https://archive.ics.uci.edu/static/public/537/cervical+cancer+behavior+risk.zip','zip'),
 'ecoli':('https://archive.ics.uci.edu/ml/machine-learning-databases/ecoli/ecoli.data',r'\s+'),
 'machine':('https://archive.ics.uci.edu/ml/machine-learning-databases/cpu-performance/machine.data',','),
 'segment':('https://archive.ics.uci.edu/ml/machine-learning-databases/image/segmentation.data',','),
 'pendigits':('https://archive.ics.uci.edu/ml/machine-learning-databases/pendigits/pendigits.tra',','),
}

UCI_BASE = 'https://archive.ics.uci.edu/ml/machine-learning-databases/'
SOURCES['letter'] = (UCI_BASE + 'letter-recognition/letter-recognition.data', ',')
PARTITIONS = {
    'segment': [('segmentation.data', 210), ('segmentation.test', 2100)],
    'pendigits': [('pendigits.tra', 7494), ('pendigits.tes', 3498)],
}
SEGMENT_COLUMNS = ['region-centroid-col', 'region-centroid-row', 'region-pixel-count',
    'short-line-density-5', 'short-line-density-2', 'vedge-mean', 'vedge-sd',
    'hedge-mean', 'hedge-sd', 'intensity-mean', 'rawred-mean', 'rawblue-mean',
    'rawgreen-mean', 'exred-mean', 'exblue-mean', 'exgreen-mean', 'value-mean',
    'saturation-mean', 'hue-mean']


def preprocess(X, method='minmax'):
    """Return finite numeric features and recorded per-column transformation."""
    X=np.asarray(X,dtype=float)
    if X.ndim!=2 or min(X.shape)==0 or not np.isfinite(X).all():
        raise ValueError('Features must be a nonempty finite matrix.')
    low,high=X.min(axis=0),X.max(axis=0)
    if method=='minmax':
        X=(X-low)/np.where(high>low,high-low,1.)
    elif method!='none':
        raise ValueError('preprocessing must be minmax or none.')
    return X,{'method':method,'min':low.tolist(),'max':high.tolist(),'decision_source':'team'}


# download one original file and verify its bytes when reusing a cache.
def _download(name,cache_dir,offline=False,part=None):
    """Return raw bytes and source provenance; optional part selects a UCI split."""
    url,_=SOURCES[name]
    cache_name = 'source'
    if part is not None:
        url = url.rsplit('/', 1)[0] + '/' + part
        cache_name = part
    path=Path(cache_dir)/'raw'/name/cache_name
    manifest=Path(str(path) + '.json')
    if path.exists():
        raw=path.read_bytes()
        expected=json.loads(manifest.read_text()) if manifest.exists() else None
        if expected is None or hashlib.sha256(raw).hexdigest()!=expected['sha256']:
            raise ValueError(f'Corrupt or unverified raw cache: {name}')
        return raw,expected
    if offline:
        raise FileNotFoundError(f'No offline cache for {name}')
    with urlopen(url,timeout=60) as response:
        raw=response.read()
    metadata={'source_url':url,'filename':url.rsplit('/', 1)[-1],
              'sha256':hashlib.sha256(raw).hexdigest(),'downloaded_at':datetime.now(timezone.utc).isoformat()}
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=Path(str(path) + '.tmp')
    temporary.write_bytes(raw)
    temporary.replace(path)
    manifest.write_text(json.dumps(metadata,indent=2))
    return raw,metadata


# combine original train and test rows without shuffling or dropping duplicates.
def _load_partitions(name, cache_dir, offline, drop_constant=True):
    """Return X, y, feature names and provenance for Segment or Pendigits.

    Validate each schema and partition count before concatenating train then
    test. Segment drops only the documented region-pixel-count after checking
    it is exactly constant. No class labels influence feature selection.
    """
    features = []
    targets = []
    sources = []
    for filename, expected_count in PARTITIONS[name]:
        raw, source = _download(name, cache_dir, offline, part=filename)
        if name == 'segment':
            lines = raw.decode('utf-8-sig').splitlines()
            header = next((line.strip() for line in lines if line.startswith('REGION-CENTROID-COL')), None)
            if header is None or header != ','.join(SEGMENT_COLUMNS).upper():
                raise ValueError(f'Unexpected Segment header: {filename}')
        X, y, columns, target = _parse(name, raw)
        expected_features = 19 if name == 'segment' else 16
        if X.shape != (expected_count, expected_features) or pd.isna(y).any():
            raise ValueError(f'Unexpected shape or missing labels in {filename}: {X.shape}')
        if not np.isfinite(X).all():
            raise ValueError(f'Nonfinite features in {filename}')
        features.append(X)
        targets.append(y)
        source['n_samples'] = len(X)
        sources.append(source)
    X = np.concatenate(features)
    y = np.concatenate(targets)
    metadata = {'sources': sources, 'partitions': [item[0] for item in PARTITIONS[name]],
                'row_order': 'train_then_test_original_order', 'rows_removed': 0,
                'dropped_columns': [], 'label_policy': 'original_source_class',
                'source_url': get_dataset_config(name)['source_url']}
    if name == 'segment':
        columns = SEGMENT_COLUMNS.copy()
        values, counts = np.unique(X[:, 2], return_counts=True)
        metadata['region_pixel_count'] = {'unique_values': values.tolist(),
            'counts': counts.tolist(), 'min': float(X[:, 2].min()),
            'max': float(X[:, 2].max()), 'variance': float(X[:, 2].var())}
        if drop_constant:
            if len(values) != 1:
                raise ValueError('region-pixel-count is not constant; refusing to drop it.')
            X = np.delete(X, 2, axis=1)
            columns.remove('region-pixel-count')
            metadata['dropped_columns'] = ['region-pixel-count']
        metadata['feature_decision'] = 'drop documented constant only; retain all rows'
        metadata['evidence'] = ['https://archive.ics.uci.edu/dataset/50/image+segmentation',
            'https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/kbs06.pdf']
    else:
        columns = [f'coordinate_{index + 1}' for index in range(16)]
        metadata['feature_decision'] = 'all 16 original pen coordinates; no subsampling'
    return X, y, columns, target, metadata


def _parse(name,raw):
    if name=='sobar_72':
        import zipfile
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            filename=next(n for n in archive.namelist() if n.lower().endswith('.csv'))
            frame=pd.read_csv(archive.open(filename))
        return frame.iloc[:,:-1].to_numpy(float),frame.iloc[:,-1].to_numpy(),list(frame.columns[:-1]),str(frame.columns[-1])
    separator=SOURCES[name][1]
    frame=pd.read_csv(io.BytesIO(raw),header=None,sep=separator,engine='python',skiprows=5 if name=='segment' else 0)
    if name in ('thyroid', 'letter'):
        features=frame.iloc[:,1:]; y=frame.iloc[:,0].to_numpy()
    elif name=='machine':
        features=frame.iloc[:,2:]; y=None
    elif name=='segment':
        features=frame.iloc[:,1:]; y=frame.iloc[:,0].to_numpy()
    else:
        first=1 if name in ('zoo','hayes_roth','ecoli') else 0
        features=frame.iloc[:,first:-1]; y=frame.iloc[:,-1].to_numpy()
    return features.to_numpy(float),y,[str(c) for c in features.columns],'source_label' if y is not None else None


# load registered features independently of evaluation labels and record every decision.
def load_dataset(name,**options):
    """Load registered data; blocked datasets require explicit exploratory opt-in.

    Options: preprocessing, cache_dir, offline, allow_unverified; Two Moons also
    requires n_samples/noise and accepts random_state/shuffle.
    """
    config=get_dataset_config(name)
    allowed={'preprocessing','cache_dir','offline','allow_unverified','n_samples','noise','random_state','shuffle'}
    unknown=set(options)-allowed
    if unknown:
        raise ValueError(f'Unknown dataset options: {sorted(unknown)}')
    blocked=config['verification_status']=='blocked'
    if blocked and not options.get('allow_unverified',False):
        raise ValueError(f'{name} is blocked for paper reproduction: {config["notes"]}')
    metadata={'verification_status':'blocked' if blocked else 'verified',
        'paper_match_status': config.get('paper_match_status', 'unresolved'),
        'exploratory': blocked or config.get('paper_match_status') == 'hypothesis_validation',
        'parser_version':2, 'row_order':'original_source_order', 'rows_removed':0,
        'dropped_columns':[], 'label_policy':'original_source_class', 'random_seed':None}
    if name=='two_moons':
        if 'n_samples' not in options or 'noise' not in options or options['noise'] is None:
            raise ValueError('Two Moons requires n_samples and explicit noise.')
        settings={k:options[k] for k in ('n_samples','noise')}
        settings.update(random_state=options.get('random_state',42),shuffle=options.get('shuffle',True))
        X,y=make_moons(**settings)
        columns=['x','y']; target='moon'; metadata.update(generator=settings,source_url=config['source_url'])
    elif name=='iris':
        source=load_iris()
        X,y=source.data,source.target
        columns=list(source.feature_names); target='species'
        metadata.update(source_url=config['source_url'],partition='sklearn bundled Iris')
    elif name in ('segment', 'segment19', 'pendigits'):
        source_name = 'segment' if name == 'segment19' else name
        X, y, columns, target, source = _load_partitions(source_name,
            options.get('cache_dir', DATA_DIR), options.get('offline', False),
            drop_constant=name != 'segment19')
        metadata.update(source)
    else:
        raw,source=_download(name,options.get('cache_dir',DATA_DIR),options.get('offline',False))
        X,y,columns,target=_parse(name,raw)
        metadata.update(source)
        metadata['sources'] = [source]
        metadata['partitions'] = [source.get('filename', source['source_url'].rsplit('/', 1)[-1])]
        if name == 'ecoli':
            columns = ['mcg', 'gvh', 'lip', 'chg', 'aac', 'alm1', 'alm2']
            metadata['dropped_columns'] = ['Sequence Name']
            metadata['feature_decision'] = 'seven UCI numeric features; identifier and target excluded'
            metadata['evidence'] = ['https://archive.ics.uci.edu/dataset/39/ecoli',
                'https://clustpy.readthedocs.io/en/latest/_modules/clustpy/data/real_uci_data.html']
    from importlib.metadata import version
    metadata['library_versions']={'numpy':np.__version__,'scikit-learn':version('scikit-learn')}
    metadata.update(feature_columns=columns,target_column=target,observed_shape={'n_samples':len(X),'n_features':X.shape[1],'n_classes':len(np.unique(y)) if y is not None else None},duplicate_rows=int(len(X)-len(np.unique(X,axis=0))))
    expected=config.get('expected_shape') or (config.get('paper_shape') if not blocked and name!='two_moons' else None)
    if expected and any(metadata['observed_shape'][k]!=v for k,v in expected.items() if v is not None):
        raise ValueError(f'{name}: observed shape does not match registered expectation: {metadata["observed_shape"]}')
    X,transformation=preprocess(X,options.get('preprocessing','minmax'))
    metadata['preprocessing']=transformation
    fingerprint=hashlib.sha256(X.tobytes()+json.dumps(metadata,sort_keys=True).encode()+('' if y is None else json.dumps(y.tolist())).encode()).hexdigest()
    metadata['dataset_fingerprint']=fingerprint
    if y is not None and y.dtype.kind == 'O':
        y = y.astype(str)
    bundle=DatasetBundle(name,X,y,metadata)
    output=Path(options.get('cache_dir',DATA_DIR))/'processed'/name
    output.mkdir(parents=True,exist_ok=True)
    cached = output/f'{fingerprint}.npz'
    if cached.exists():
        with np.load(cached, allow_pickle=False) as stored:
            if not np.array_equal(stored['X'], X) or not np.array_equal(stored['y'], np.asarray([]) if y is None else y):
                raise ValueError(f'Corrupt processed cache: {name}')
            bundle.X = stored['X'].copy()
            bundle.y = None if y is None else stored['y'].copy()
    else:
        np.savez_compressed(cached,X=X,y=np.asarray([]) if y is None else y)
    (output/f'{fingerprint}.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf-8')
    return bundle
