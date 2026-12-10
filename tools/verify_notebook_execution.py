"""Execute the four default archive reviews without credentials or external data."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-outputs', action='store_true')
    args = parser.parse_args()
    output = ROOT / 'tmp/notebook-execution'
    output.mkdir(parents=True, exist_ok=True)
    environment = {key: value for key, value in os.environ.items()
                   if not key.startswith(('WANDB_', 'GDPC_', 'COLAB_'))}
    environment['PYTHONUTF8'] = '1'
    records = []
    registry = json.loads((ROOT / 'configs/report_evidence.json').read_text(encoding='utf-8'))
    selected_files = {path for value in registry['selected'].values()
                      for path in (ROOT / value).rglob('*') if path.is_file()}
    original_hashes = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in selected_files}
    for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
        notebook = nbformat.read(path, as_version=4)
        source_hash = hashlib.sha256(json.dumps(
            [cell.source for cell in notebook.cells], ensure_ascii=False).encode()).hexdigest()
        # Fail if archive review attempts an HTTP download or starts model fitting.
        guard = nbformat.v4.new_code_cell('''import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import urllib.request
import requests
def forbidden(*args, **kwargs):
    raise RuntimeError("Archive review attempted a network request or model fit.")
urllib.request.urlopen = forbidden
requests.sessions.Session.request = forbidden
from src.gdpc import GDPC
from src.dpc import DPC
from src.kmeans import KMeansClusterer
from src.fcm import FCM
for model in [GDPC, DPC, KMeansClusterer, FCM]:
    model.fit = forbidden
''')
        notebook.cells.insert(0, guard)
        NotebookClient(notebook, timeout=240, kernel_name='python3',
                       resources={'metadata': {'path': str(ROOT)}}).execute(env=environment)
        notebook.cells.pop(0)
        for count, cell in enumerate((c for c in notebook.cells if c.cell_type == 'code'), 1):
            cell.execution_count = count
            assert not any(item.output_type == 'error' for item in cell.outputs)
        rendered = nbformat.writes(notebook)
        (output / path.name).write_text(rendered, encoding='utf-8', newline='\n')
        if args.save_outputs:
            path.write_text(rendered, encoding='utf-8', newline='\n')
        records.append({'notebook': path.name, 'source_sha256': source_hash,
                        'executed_code_cells': sum(c.cell_type == 'code' for c in notebook.cells),
                        'status': 'passed', 'mode': 'archive', 'fresh_measurement': False,
                        'http_and_estimator_fit_blocked': True})
        print(path.name + ': archive Run All passed', flush=True)
    assert all(hashlib.sha256(path.read_bytes()).hexdigest() == digest
               for path, digest in original_hashes.items()), 'Archive review changed selected evidence.'
    receipt = {'status': 'passed', 'platform': sys.platform,
               'python': sys.version.split()[0], 'timestamp': datetime.now(timezone.utc).isoformat(),
               'scope': 'Default archive review on local Jupyter. Not a new Colab measurement.',
               'credentials_required': False, 'selected_evidence_unchanged': True,
               'notebooks': records}
    destination = ROOT / 'results/colab/notebook_execution_validation.json'
    destination.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
