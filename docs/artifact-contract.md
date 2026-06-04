# Artifact Contract

`agentic-tabular-ml` workflows write all run artifacts into a single output directory. For CLI runs, this is the exact directory passed with `--output`.

## Required Artifacts

Every complete run must generate these files:

- `data_profile.md`
- `leakage_report.md`
- `model_comparison.csv`
- `metrics.json`
- `feature_importance.csv`
- `model_card.md`
- `final_report.md`
- `model.pkl`
- `run_manifest.json`
- `resolved_task.yaml`

The first eight files are the model review artifacts. `run_manifest.json` and `resolved_task.yaml` make the run reproducible and auditable.

## `run_manifest.json`

`run_manifest.json` must be valid JSON and contain:

- `run_name`
- `dataset_path`
- `target`
- `task_type`
- `row_count`
- `column_count`
- `models_trained`
- `artifacts`
- `created_at`

`artifacts` must list the required artifact filenames. `created_at` is an ISO-8601 UTC timestamp for the manifest creation time.

## `resolved_task.yaml`

`resolved_task.yaml` records the effective task configuration after defaults and CLI overrides are applied. It must include resolved paths for:

- dataset path
- output directory

Use this file to review exactly what the agent ran, especially when `--output` overrides the task file.

## Review Rules

- Reports must be produced by scripts, not written from memory or guessed.
- Metrics must come from `metrics.json` and `model_comparison.csv`.
- The workflow must stop if the dataset file is missing, the target column is missing, or the task type is unsupported.
- The generated model is a baseline experiment artifact, not a production-ready model.
