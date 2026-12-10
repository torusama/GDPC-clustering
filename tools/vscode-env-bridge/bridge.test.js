const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs/promises');
const os = require('node:os');
const vm = require('node:vm');
const {requestFromOutputs, notebookRoot, payloadFromEnv} = require('./bridge');
const token = '0123456789abcdef0123456789abcdef';

test('accepts only execution stdout with a complete request token', () => {
  const output = (mime, text) => [{items: [{mime, data: Buffer.from(text)}]}];
  assert.equal(requestFromOutputs(output('application/vnd.code.notebook.stdout',
    `GDPC_VSCODE_ENV_REQUEST:${token}\n`)), token);
  assert.equal(requestFromOutputs(output('application/x.notebook.stream.stdout',
    `GDPC_VSCODE_ENV_REQUEST:${token}\r\n`)), token);
  assert.equal(requestFromOutputs(output('text/plain', `GDPC_VSCODE_ENV_REQUEST:${token}\n`)), undefined);
  assert.equal(requestFromOutputs(output('application/vnd.code.notebook.stdout',
    'GDPC_VSCODE_ENV_REQUEST:../../outside\n')), undefined);
});

test('reads quoted values and filters unrelated passwords', () => {
  const payload = JSON.parse(payloadFromEnv(
    'WANDB_API_KEY="fixture-key"\nWANDB_PROJECT=project # comment\nPASSWORD=private\nWANDB_MODE=online\n', token));
  assert.deepEqual(payload, {request: token, environment: {
    WANDB_API_KEY: 'fixture-key', WANDB_PROJECT: 'project', WANDB_MODE: 'online',
  }});
});

test('rejects missing credentials and invalid requests', () => {
  assert.throws(() => payloadFromEnv('WANDB_API_KEY=   \n', token), /missing/);
  assert.throws(() => payloadFromEnv('WANDB_API_KEY=fixture\n', '../path'), /Invalid/);
});

test('only known task notebooks can request their own checkout', () => {
  const root = path.resolve('project');
  assert.equal(notebookRoot(path.join(root, 'notebooks', '03_ablation_study.ipynb')), root);
  assert.equal(notebookRoot(path.join(root, 'notebooks', '04_new_dataset.ipynb')), root);
  assert.equal(notebookRoot(path.join(root, 'notebooks', '01_clustering_performance.ipynb')), root);
  assert.equal(notebookRoot(path.join(root, 'notebooks', '02_runtime_comparison.ipynb')), root);
  assert.equal(notebookRoot(path.join(root, 'notebooks', 'other.ipynb')), undefined);
  assert.equal(notebookRoot(path.join(root, 'other', '04_new_dataset.ipynb')), undefined);
});

test('extension responds automatically to new outputs using Colab transport', async t => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'gdpc-env-test-'));
  t.after(() => fs.rm(root, {recursive: true, force: true}));
  await fs.mkdir(path.join(root, 'src'));
  await fs.mkdir(path.join(root, 'configs'));
  await fs.writeFile(path.join(root, 'src', 'gdpc.py'), '');
  await fs.writeFile(path.join(root, 'configs', 'experiments.json'), '{}');
  await fs.writeFile(path.join(root, '.env'), 'WANDB_API_KEY=fixture\nPASSWORD=never-transfer\n');
  await fs.mkdir(path.join(root, 'notebooks'));
  await fs.writeFile(path.join(root, 'notebooks/04_new_dataset.ipynb'), JSON.stringify({cells: [
    {cell_type: 'code', source: ['print(1)'], outputs: [{old: 'output'}], execution_count: 9},
  ]}));
  let listener, provider, uploaded;
  const errors = [];
  const fake = {
    EventEmitter: class { event = () => {}; dispose() {} },
    Disposable: class {},
    FileType: {File: 1},
    FileSystemError: {FileNotFound: () => new Error('missing')},
    Uri: {from: data => data},
    workspace: {
      isTrusted: true,
      registerFileSystemProvider: (scheme, value) => { provider = value; return {}; },
      getWorkspaceFolder: () => ({uri: {fsPath: root}}),
      onDidChangeNotebookDocument: value => { listener = value; return {}; },
    },
    extensions: {getExtension: () => ({activate: async () => {}})},
    window: {showErrorMessage: value => errors.push(value)},
    commands: {executeCommand: async (command, uri, selected) => {
      assert.equal(command, 'colab.upload');
      assert.equal(selected.length, 1);
      assert.equal(selected[0], uri);
      assert.equal(provider.stat(uri).type, 1);
      uploaded = JSON.parse(provider.readFile(uri));
    }},
  };
  const module = {exports: {}};
  vm.runInNewContext(await fs.readFile(path.join(__dirname, 'extension.js'), 'utf8'), {
    module, Buffer, require: name => name === 'vscode' ? fake : require(name),
  });
  module.exports.activate({subscriptions: []});
  assert.equal(uploaded, undefined, 'opening the extension alone must not send secrets');
  const event = {
    notebook: {uri: {scheme: 'file', fsPath: path.join(root, 'notebooks', '04_new_dataset.ipynb')}},
    cellChanges: [{outputs: [{items: [{mime: 'application/vnd.code.notebook.stdout',
      data: Buffer.from(`GDPC_VSCODE_ENV_REQUEST:${token}\n`)}]}]}],
  };
  listener(event);
  for (let attempt = 0; !uploaded && !errors.length && attempt < 100; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 10));
  }
  assert.deepEqual(errors, []);
  assert.equal(uploaded.request, token);
  assert.deepEqual(uploaded.environment, {WANDB_API_KEY: 'fixture'});
  assert.equal(uploaded.source_files['src/gdpc.py'], '');
  const copiedNotebook = JSON.parse(Buffer.from(uploaded.source_files['notebooks/04_new_dataset.ipynb'], 'base64'));
  assert.deepEqual(copiedNotebook.cells[0].outputs, []);
  assert.equal(copiedNotebook.cells[0].execution_count, null);
  await new Promise(resolve => setImmediate(resolve));
  assert.throws(() => provider.readFile({path: `/.gdpc-wandb-${token}.json`}), /missing/);
  uploaded = undefined;
  listener(event);
  await new Promise(resolve => setTimeout(resolve, 30));
  assert.equal(uploaded, undefined, 'duplicate outputs must not resend the key');
});
