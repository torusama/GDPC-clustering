# Project documentation

| Document | Contents |
| --- | --- |
| [Getting started](getting-started.md) | Local setup, Colab execution, archive reuse, and tracking modes |
| [Architecture](architecture.md) | Data flow, shared interfaces, and repository layout |
| [Development guide](BASE.md) | Data and algorithm contracts, configuration, and coding conventions |
| [Project plan](project-plan.md) | Work packages, datasets, deliverables, and dependencies |
| [Remaining work](REMAINING_WORK.md) | Verified status, known limits, and external deliverables |
| [Experiment index](experiments.md) | Colab notebooks, selected archives, and public W&B run links |
| [Experiment results](EXPERIMENT_RESULTS.md) | Selected measurements, comparisons, and reproduction limits |
| [Experiment 01](EXPERIMENT01.md) | Table 6 results, dataset audit, and author-code comparison |
| [Experiment 02](EXPERIMENT02.md) | Colab timing protocol, measurements, and environment |
| [Experiments 03/04](EXPERIMENT03_04.md) | Core-ratio ablation and Iris results |
| [Kaggle run records](KAGGLE_RUNS.md) | Compute-job provenance and output locations |
| [Machine reconstruction](MACHINE_RECONSTRUCTION.md) | UCI PRP ranges, candidate schemas, and label uncertainty |
| [Task 06 investigation](TASK06_INVESTIGATION.md) | Dataset sources, author code, timeout analysis, and reproduction limits |
| [Task 06 timeout review](TASK06_TIMEOUT_REVIEW.md) | Per-dataset runtime budgets and evidence versus hypotheses |
| [DPC implementation](DPC.md) | Formulation, deterministic tie rules, validation behavior, and limits |
| [Task 04 review](TASK04_REPORT.md) | DPC implementation review, evidence, and known boundaries |
| [Experimental protocol](experimental_protocol.md) | Parameters, metric definitions, timing scope, and comparison limits |
| [References](references.md) | Research papers and software references |
| [Assignment summary](assignment.md) | English checklist of the official project requirements |

Dataset sources, processing rules, and checksums are documented in [data/README.md](../data/README.md). The original paper is [paper/paper.pdf](../paper/paper.pdf). The repository-root [Report.pdf](../Report.pdf) is preserved as the current working copy; review the final Overleaf export after Phát uploads the updated source. The ignored `report/` directory contains local LaTeX source and generated evidence tables.

The teaching assistant approved Google Colab as the Molab alternative for this group because the new Molab account was waitlisted. The submitted report and maintained, submission-facing project documentation use English. Historical Marimo `.py` sources remain in the repository because the Kaggle job builders use them and their source hashes are part of archived run provenance; the current public Colab notebooks are indexed in the [notebook guide](../notebooks/README.md).
