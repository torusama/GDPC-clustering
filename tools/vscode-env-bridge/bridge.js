const path = require('node:path');
const dotenv = require('dotenv');

const PREFIX = 'GDPC_VSCODE_ENV_REQUEST:';
const ALLOWED = new Set([
  'WANDB_API_KEY', 'WANDB_PROJECT', 'WANDB_ENTITY', 'WANDB_MODE', 'WANDB_BASE_URL',
]);
const NOTEBOOKS = new Set([
  '01_clustering_performance.ipynb', '02_runtime_comparison.ipynb',
  '03_ablation_study.ipynb', '04_new_dataset.ipynb',
]);

function requestFromOutputs(outputs) {
  for (const output of outputs) {
    for (const item of output.items) {
      if (item.mime !== 'application/vnd.code.notebook.stdout' &&
          item.mime !== 'application/x.notebook.stream.stdout') continue;
      const match = Buffer.from(item.data).toString('utf8')
        .match(/(?:^|\n)GDPC_VSCODE_ENV_REQUEST:([a-f0-9]{32})(?:\r?\n|$)/);
      if (match) return match[1];
    }
  }
  return undefined;
}

function notebookRoot(filename) {
  if (!NOTEBOOKS.has(path.basename(filename)) ||
      path.basename(path.dirname(filename)) !== 'notebooks') return undefined;
  return path.dirname(path.dirname(filename));
}

function payloadFromEnv(contents, request, sourceFiles = {}) {
  if (!/^[a-f0-9]{32}$/.test(request)) throw new Error('Invalid environment request.');
  const parsed = dotenv.parse(contents);
  const environment = Object.fromEntries(Object.entries(parsed)
    .filter(([name, value]) => ALLOWED.has(name) && value.trim()));
  if (!environment.WANDB_API_KEY) throw new Error('WANDB_API_KEY is missing from .env.');
  const payload = {request, environment};
  if (Object.keys(sourceFiles).length) payload.source_files = sourceFiles;
  return Buffer.from(JSON.stringify(payload), 'utf8');
}

module.exports = {PREFIX, ALLOWED, requestFromOutputs, notebookRoot, payloadFromEnv};
