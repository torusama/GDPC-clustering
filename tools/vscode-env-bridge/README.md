# Local W&B environment for VS Code + Colab

This workspace helper reads `.env` in the local GDPC checkout when the configuration
cell of a task notebook (01–04) requests it. It filters to `WANDB_API_KEY`, `WANDB_PROJECT`,
`WANDB_ENTITY`, `WANDB_MODE`, and `WANDB_BASE_URL`, then uses the installed Google
Colab extension's authenticated file transport. It does not use the Jupyter proposed API.

The handoff also carries the local `src/*.py`, `configs/*.json`, runtime requirements
and the active notebook with saved outputs removed. Notebook setup installs those
public files before importing experiment code, so a cloned branch cannot silently
substitute an older implementation. The `.env` itself is never copied into the
source snapshot; only the listed W&B variables are transferred.

The temporary transfer file exists only in memory. The receiving notebook deletes
the temporary runtime JSON after loading it. Credentials are never inserted in
notebook source, outputs, repository settings or the extension package. The helper
only responds to new execution outputs, inside trusted local GDPC workspaces; it
does not forward credentials simply because a saved notebook was opened.

After installing, run **Developer: Reload Window** once. Open a task notebook
and use the normal **Run All** button with its Colab kernel. When several Colab
servers are assigned, the Colab extension asks which one should receive the settings.
Choose the server running the notebook. This is a runtime selection, not a key prompt.

Local Python kernels continue to read the repository `.env` directly. The helper
is unnecessary when tracking is disabled or archived evidence is being viewed.
Notebook 02 still reads its archive by default; authentication is prepared only
after explicitly enabling a fresh online run.

Install/reinstall from the repository root:

```powershell
npm --prefix tools/vscode-env-bridge ci
python tools/vscode-env-bridge/package_extension.py
code --install-extension tmp/gdpc-env-bridge.vsix --force
```

The generated VSIX includes only extension code, its manifest and `dotenv`.
It never includes the project's `.env`. Remove with
`code --uninstall-extension gdpc-local.gdpc-env-bridge`.
