"""Download the completed notebook evidence without printing authentication data."""
import hashlib
import json
from pathlib import Path
import re
import shutil

from dotenv import dotenv_values
import wandb


ROOT = Path(__file__).resolve().parents[1]


def main():
    environment = dotenv_values(ROOT / '.env')
    api = wandb.Api(api_key=environment.get('WANDB_API_KEY'),
                    overrides={'base_url': environment.get('WANDB_BASE_URL') or 'https://api.wandb.ai'}, timeout=60)
    records = []
    for experiment, name in [('03', '03_ablation_study.ipynb'), ('04', '04_new_dataset.ipynb')]:
        path = ROOT / 'notebooks' / name
        notebook = json.loads(path.read_text(encoding='utf-8'))
        output = '\n'.join(''.join(item.get('text', [])) for cell in notebook['cells'] for item in cell.get('outputs', []))
        match = re.search(r'Artifact: (datamining-gdpc/gdpc-reproduction/[^\s]+)', output)
        if not match:
            raise ValueError('The notebook has no completed W&B artifact receipt: ' + name)
        artifact = api.artifact(match[1], type='experiment-evidence')
        destination = ROOT / 'results/colab' / ('experiment' + experiment) / artifact.name.replace(':', '-')
        destination.mkdir(parents=True, exist_ok=True)
        downloaded = Path(artifact.download(root=str(destination)))
        manifest = json.loads((downloaded / 'manifest.json').read_text(encoding='utf-8'))
        run_id = manifest['tracking_run_id']
        run = api.run('datamining-gdpc/gdpc-reproduction/' + run_id)
        backup = ROOT / 'results/colab/submitted_notebooks/20261210' / name
        backup.parent.mkdir(parents=True, exist_ok=True)
        if backup.exists() and backup.read_bytes() != path.read_bytes():
            original = json.loads(backup.read_text(encoding='utf-8'))
            original_output = '\n'.join(''.join(item.get('text', [])) for cell in original['cells'] for item in cell.get('outputs', []))
            if match[1] not in original_output:
                raise FileExistsError('A different run already owns this submitted-notebook backup.')
        if not backup.exists():
            shutil.copyfile(path, backup)
        record = dict(experiment_id=experiment, artifact=match[1], run_id=run_id,
                      run_url=run.url, run_state=run.state,
                      local_directory=destination.relative_to(ROOT).as_posix(),
                      submitted_notebook=backup.relative_to(ROOT).as_posix(),
                      notebook_sha256=hashlib.sha256(backup.read_bytes()).hexdigest(),
                      file_count=len(list(downloaded.rglob('*'))))
        records.append(record)
        print(json.dumps(record, ensure_ascii=True))
    result = ROOT / 'results/colab/20261210_download_receipt.json'
    result.write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
    runs = api.runs('datamining-gdpc/gdpc-reproduction', order='-created_at', per_page=50)
    recent = []
    for index, run in enumerate(runs):
        if index >= 30:
            break
        recent.append(dict(id=run.id, name=run.name, state=run.state, url=run.url,
                           experiment_id=run.config.get('experiment_id')))
    (ROOT / 'results/colab/project_runs.json').write_text(json.dumps(recent, indent=2) + '\n', encoding='utf-8')
    print('Downloaded artifacts and saved the recent run index.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('Audit failed:', type(error).__name__)
        raise SystemExit(1)
