# Artifact Contract

`ml-agent-skills` tabular workflow runs write all artifacts into a single output directory. For CLI runs, this is the exact directory passed with `--output`.

## Required Artifacts

Every complete run must generate these 11 files:

- `data_profile.md`
- `leakage_report.md`
- `model_comparison.csv`
- `metrics.json`
- `threshold_report.csv`
- `feature_importance.csv`
- `model_card.md`
- `final_report.md`
- `model.pkl`
- `run_manifest.json`
- `resolved_task.yaml`

The first nine files are the model review artifacts. `run_manifest.json` and `resolved_task.yaml` make the run reproducible and auditable.

## `run_manifest.json`

`run_manifest.json` must be valid JSON and contain:

- `run_name`
- `dataset_path`
- `dataset_path_original`
- `dataset_path_resolved`
- `target`
- `task_type`
- `leakage_policy`
- `row_count`
- `column_count`
- `class_balance`
- `models_trained`
- `best_model`
- `warnings`
- `artifacts`
- `created_at`

`artifacts` must list the required artifact filenames. `created_at` is an ISO-8601 UTC timestamp for the manifest creation time.

`dataset_path` is kept for backward compatibility and should match `dataset_path_resolved`. New consumers should prefer `dataset_path_original` for the user-provided path and `dataset_path_resolved` for the absolute path used during execution.

## `resolved_task.yaml`

`resolved_task.yaml` records the effective task configuration after defaults and CLI overrides are applied. It should preserve the user-provided dataset path when possible and also include the resolved absolute dataset path.

It must include paths for:

- dataset path as provided
- resolved dataset path
- output directory

Use this file to review exactly what the agent ran, especially when `--output` overrides the task file.

## `threshold_report.csv`

`threshold_report.csv` must contain one row per evaluated model and probability threshold. It must include at least thresholds `0.1` through `0.9` in `0.1` increments.

Required columns:

- `model`
- `threshold`
- `precision`
- `recall`
- `f1`
- `predicted_positive_rate`

## Review Rules

- Reports must be produced by scripts, not written from memory or guessed.
- Metrics must come from `metrics.json` and `model_comparison.csv`.
- Threshold trade-offs must come from `threshold_report.csv`.
- The workflow must stop if the dataset file is missing, the target column is missing, or the task type is unsupported.
- If `leakage_policy: fail` is configured, the workflow must stop before training when high severity leakage candidates are found.
- The generated model is a baseline experiment artifact, not a production-ready model.
