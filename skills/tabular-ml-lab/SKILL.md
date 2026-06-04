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
- Writes all artifacts to `outputs/<run_name>/`.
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

Read the task file before running scripts. Confirm:

- `data.format` is `csv`.
- `task.type` is `binary_classification`.
- `data.path` points to an existing CSV.
- `data.target` exists in that CSV.
- `run.random_seed` is present or defaults to `42`.
- Output will be written to `run.output_dir/run.name`.

## Workflow

Run the scripts in order:

macOS/Linux:

```bash
.venv/bin/python scripts/inspect_dataset.py --task path/to/task.yaml
.venv/bin/python scripts/train_baseline.py --task path/to/task.yaml
.venv/bin/python scripts/evaluate_model.py --task path/to/task.yaml
.venv/bin/python scripts/render_report.py --task path/to/task.yaml
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\inspect_dataset.py --task path\to\task.yaml
.\.venv\Scripts\python.exe scripts\train_baseline.py --task path\to\task.yaml
.\.venv\Scripts\python.exe scripts\evaluate_model.py --task path\to\task.yaml
.\.venv\Scripts\python.exe scripts\render_report.py --task path\to\task.yaml
```

If a step fails, stop and report the failing command, error, and likely fix. Do not skip ahead and do not invent missing artifacts.

## Required Artifacts

After the workflow completes, verify these files exist:

- `data_profile.md`
- `leakage_report.md`
- `model_comparison.csv`
- `metrics.json`
- `feature_importance.csv`
- `model_card.md`
- `final_report.md`
- `model.pkl`

## Reporting Expectations

When summarizing results for a user:

- Mention the selected baseline model and holdout metrics.
- Mention leakage warnings if any are present.
- State that results are local baseline experiment results, not production validation.
- Include limitations and recommended next steps from the generated reports.
- If metrics look unusually strong, call out that leakage, small sample size, or an easy synthetic example may explain them.
