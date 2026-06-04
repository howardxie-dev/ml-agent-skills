---
name: tabular-ml-lab
description: Use when an agent needs to run or explain a reproducible local tabular ML baseline experiment from task.yaml for CSV binary classification, including dataset inspection, leakage screening, Logistic Regression and RandomForest baselines, holdout metrics, feature importance, model card, final report, and model artifact. Compatible with Codex, Claude Code, and Agent Skills compatible tools.
---

# Tabular ML Lab

Use this skill to run a local, reproducible tabular ML baseline experiment from a `task.yaml` file.

## Scope

- Supports CSV input only.
- Supports `binary_classification` only.
- Trains Logistic Regression and RandomForestClassifier baselines.
- Uses uv, `.python-version`, and `uv.lock` for environment management.
- Writes all artifacts to the configured or explicitly requested output directory.
- Does not implement Web UI, notebook/browser control, deployment, monitoring, or production AutoML.
- Do not claim the trained model is production-ready.

## Preconditions

Work from the `agentic-tabular-ml` repository root. If `.venv/` is missing or imports fail, initialize the Python environment first:

macOS/Linux:

```bash
bash scripts/bootstrap_env.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\bootstrap_env.ps1
```

If uv is not installed and the user agrees to a repository-local uv install, run:

macOS/Linux:

```bash
INSTALL_UV=1 bash scripts/bootstrap_env.sh
```

Windows PowerShell:

```powershell
$env:INSTALL_UV = "1"
powershell -ExecutionPolicy Bypass -File scripts\bootstrap_env.ps1
```

Do not silently install global tools. The `INSTALL_UV=1` path installs uv into `.tools/bin/` on macOS/Linux or `.tools\bin\` on Windows for this repository without modifying shell profiles.

Read the task file before running any command. Confirm:

- `data.format` is `csv`.
- `task.type` is `binary_classification`.
- `data.path` points to an existing CSV.
- `data.target` exists in that CSV.
- `run.random_seed` is present or defaults to `42`.
- Output will be written to the requested output directory.

Stop and report the error if the dataset file is missing, the target column is missing, or `task.type` is unsupported.

## Workflow

Preferred one-command workflow:

```bash
uv run atm run path/to/task.yaml --output path/to/output_dir
```

Use staged scripts only when the user or debugging context needs phase-by-phase execution. Do not skip inspection and train directly.

macOS/Linux:

```bash
.venv/bin/python scripts/inspect_dataset.py --task path/to/task.yaml --output path/to/output_dir
.venv/bin/python scripts/train_baseline.py --task path/to/task.yaml --output path/to/output_dir
.venv/bin/python scripts/evaluate_model.py --task path/to/task.yaml --output path/to/output_dir
.venv/bin/python scripts/render_report.py --task path/to/task.yaml --output path/to/output_dir
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\inspect_dataset.py --task path\to\task.yaml --output path\to\output_dir
.\.venv\Scripts\python.exe scripts\train_baseline.py --task path\to\task.yaml --output path\to\output_dir
.\.venv\Scripts\python.exe scripts\evaluate_model.py --task path\to\task.yaml --output path\to\output_dir
.\.venv\Scripts\python.exe scripts\render_report.py --task path\to\task.yaml --output path\to\output_dir
```

If a step fails, stop and report the failing command, error, and likely fix. Do not skip ahead.

## Required Artifacts

After the workflow completes, verify these files exist:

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

## Reporting Expectations

When summarizing results for a user:

- Mention the selected baseline model and holdout metrics.
- Mention leakage warnings if any are present.
- Mention class imbalance warnings if present.
- Mention that `threshold_report.csv` can be used to review threshold trade-offs.
- State that results are local baseline experiment results, not production validation.
- Include limitations and recommended next steps from the generated reports.
- If metrics look unusually strong, call out that leakage, small sample size, or an easy synthetic example may explain them.
- Do not invent metrics, reports, model results, or artifact contents.
- Reports and summaries must come from actual script output files in the output directory.
