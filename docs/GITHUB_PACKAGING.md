# Repository packaging

The submission includes source/configuration, four active Colab notebooks, the original paper, the report, selected measurements, exact inputs, labels and manifests. `configs/report_evidence.json` identifies the selected archives; historical evidence remains separately identified.

Credentials, virtual environments, caches, temporary exports and editor state are excluded. Keep `.env` local. The optional VS Code bridge transfers only permitted settings/source to a remote kernel.

Before publishing changes, validate the selected evidence and notebook archive paths using the [setup guide](getting-started.md). Check that report values and notebook links agree with the selection and that no maintained links target removed documents. Public W&B access requires an anonymous check of every selected run; successful authenticated access alone does not establish public access.
