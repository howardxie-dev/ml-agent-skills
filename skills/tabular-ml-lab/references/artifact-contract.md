# Artifact Contract

Every complete run must generate:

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

`run_manifest.json` must include:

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

`resolved_task.yaml` should preserve the user-provided dataset path when possible and include the resolved absolute dataset path.

`outputs/` is ignored by git. Do not commit `model.pkl`.
