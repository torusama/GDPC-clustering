# Historical Kaggle CPU Runs

Kaggle was used to collect selected 03/04 evidence before the teaching assistant approved Colab in place of Molab. The notebooks now published for the project use Colab. The run records below document where the saved archives came from; they are not the current notebook hosting links.

## Jobs

| Job | Link | Scope |
| --- | --- | --- |
| Linux smoke check | [smoke](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-smoke) | Data, implementation, and author-code checks on Zoo |
| Author implementation on Pendigits | [Pendigits](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-pendigits) | Original function with an I/O adapter; four-hour budget |
| Author implementation on Letter | [Letter](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-letter) | Original function with an I/O adapter; eight-hour budget |
| Experiment 03 | [ablation](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-03) | Ten configurations; saved session and HTML outputs |
| Experiment 04 | [Iris](https://www.kaggle.com/code/vtan2405/gdpc-cpu-20261204-04) | Four methods; saved session and HTML outputs |
| Machine PRP reconstruction | [Machine](https://www.kaggle.com/code/vtan2405/gdpc-machine-prp-20261205-run) | Ten 6d/7d runs using a label hypothesis that is not confirmed by the paper |

Job completion only means the script exited; an author-code run can still hit its own time budget. Check the collected manifest and author status before interpreting a result.

## Provenance and collection

- Snapshots record file hashes, the base commit, and the author-code source URL. They may include working-tree changes that had not been committed when the job was prepared.
- Payloads contain only the Python source, configuration, required notebooks and datasets, metadata, original implementation, and pinned `perpy` package. They exclude `.env` and local virtual environments.
- Source datasets were shared through a private Kaggle dataset. Their third-party licenses remain unchanged.
- Payload hashes were checked before extraction. Jobs used isolated temporary environments and saved output manifests, package versions, result tables, labels, logs, and offline W&B records.
- Kaggle runtimes are not pooled with the local Windows timing batch. CPU and library environments differ.
- The synthetic Two Moons input was checked against the local snapshot; all five ablation ratios in a job used the same generated matrix.
- The author-code adapter changed interactive file loading only. It did not modify the clustering algorithm.

The collector and snapshot preparation scripts are retained under `benchmarks/`. Example commands for checking and downloading historical jobs:

```bash
kaggle kernels status vtan2405/gdpc-cpu-20261204-pendigits
kaggle kernels logs vtan2405/gdpc-cpu-20261204-pendigits
kaggle kernels output vtan2405/gdpc-cpu-20261204-03 -p results/kaggle/03-v1
```

Inspect `bootstrap_status.json`, `results/job.json`, source hashes, dataset fingerprints, and per-method status before combining files. See [remaining work](REMAINING_WORK.md) for the current evidence and limits.
