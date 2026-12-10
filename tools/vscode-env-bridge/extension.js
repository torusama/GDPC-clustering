const vscode = require('vscode');
const fs = require('node:fs/promises');
const path = require('node:path');
const {requestFromOutputs, notebookRoot, payloadFromEnv} = require('./bridge');

async function sourceSnapshot(root, notebookPath) {
  const files = {};
  for (const [folder, suffix] of [['src', '.py'], ['configs', '.json']]) {
    for (const filename of await fs.readdir(path.join(root, folder))) {
      if (filename.endsWith(suffix)) {
        const candidate = path.join(root, folder, filename);
        const stat = await fs.lstat(candidate);
        if (stat.isFile() && !stat.isSymbolicLink()) {
          files[folder + '/' + filename] = (await fs.readFile(candidate)).toString('base64');
        }
      }
    }
  }
  for (const filename of ['requirements-colab.txt', 'pyproject.toml']) {
    try { files[filename] = (await fs.readFile(path.join(root, filename))).toString('base64'); }
    catch (error) { if (error.code !== 'ENOENT') throw error; }
  }
  // Strip saved outputs so the remote source cannot be mistaken for a completed run.
  const notebook = JSON.parse(await fs.readFile(notebookPath, 'utf8'));
  for (const cell of notebook.cells) {
    if (cell.cell_type === 'code') { cell.outputs = []; cell.execution_count = null; }
  }
  files['notebooks/' + path.basename(notebookPath)] = Buffer.from(JSON.stringify(notebook), 'utf8').toString('base64');
  return files;
}

function activate(context) {
  // A virtual file avoids writing a second copy of the key to the local disk.
  const files = new Map();
  const handled = new Set();
  const changed = new vscode.EventEmitter();
  const provider = {
    onDidChangeFile: changed.event,
    watch: () => new vscode.Disposable(() => {}),
    stat: uri => {
      const data = files.get(uri.path);
      if (!data) throw vscode.FileSystemError.FileNotFound(uri);
      return {type: vscode.FileType.File, ctime: 0, mtime: 0, size: data.length};
    },
    readFile: uri => {
      const data = files.get(uri.path);
      if (!data) throw vscode.FileSystemError.FileNotFound(uri);
      return data;
    },
    readDirectory: () => [],
    createDirectory: () => { throw vscode.FileSystemError.NoPermissions(); },
    writeFile: () => { throw vscode.FileSystemError.NoPermissions(); },
    delete: () => { throw vscode.FileSystemError.NoPermissions(); },
    rename: () => { throw vscode.FileSystemError.NoPermissions(); },
  };
  context.subscriptions.push(changed,
    vscode.workspace.registerFileSystemProvider('gdpc-env', provider, {isReadonly: true}));

  async function supply(notebook, outputs) {
    if (!vscode.workspace.isTrusted || notebook.uri.scheme !== 'file') return;
    const request = requestFromOutputs(outputs);
    const root = notebookRoot(notebook.uri.fsPath);
    if (!request || !root || handled.has(request)) return;
    // Only a local GDPC checkout may request its own .env, never another folder.
    if (!vscode.workspace.getWorkspaceFolder(notebook.uri)) return;
    handled.add(request);
    let uri;
    try {
      await fs.access(path.join(root, 'src', 'gdpc.py'));
      await fs.access(path.join(root, 'configs', 'experiments.json'));
      const contents = await fs.readFile(path.join(root, '.env'));
      const sources = await sourceSnapshot(root, notebook.uri.fsPath);
      const payload = payloadFromEnv(contents, request, sources);
      uri = vscode.Uri.from({scheme: 'gdpc-env', path: `/.gdpc-wandb-${request}.json`});
      files.set(uri.path, payload);
      await vscode.extensions.getExtension('google.colab').activate();
      // Colab's own authenticated file transport; no key in a cell or its history.
      // With several assigned servers Colab asks which server to use.
      await vscode.commands.executeCommand('colab.upload', uri, [uri]);
    } catch {
      // Do not expose file contents, credentials or exception text in the UI.
      vscode.window.showErrorMessage(
        'GDPC: could not load .env. Check WANDB_API_KEY in the repository root and the Colab connection.');
    } finally {
      if (uri) files.delete(uri.path);
    }
  }

  context.subscriptions.push(vscode.workspace.onDidChangeNotebookDocument(event => {
    for (const change of event.cellChanges) {
      if (change.outputs) void supply(event.notebook, change.outputs);
    }
  }));
}

module.exports = {activate};
