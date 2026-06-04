# agentic-tabular-ml

A portable Agent Skill for reproducible tabular ML experiments, compatible with Codex, Claude Code, and Agent Skills compatible tools.

`agentic-tabular-ml` is not a production AutoML platform. It does not provide a SaaS backend, Web UI, notebook control, model deployment, monitoring, or production-readiness guarantees. The project is a local, reproducible workflow package that agents can run from a `task.yaml` file to inspect a CSV dataset, train simple baselines, evaluate a seeded holdout split, and produce reviewable artifacts.

## v0.1 Scope

- CSV input only
- Binary classification only
- Seeded local train/test split
- Baselines: Logistic Regression and RandomForestClassifier
- Dependencies: pandas, scikit-learn, PyYAML
- Environment management: uv, `.python-version`, and `uv.lock`
- Outputs written to `outputs/<run_name>/`
- Reports include limitations and recommended next steps

## Install

This project uses uv to manage the Python environment.

macOS/Linux, if uv is already installed:

```bash
bash scripts/bootstrap_env.sh
```

macOS/Linux, if uv is not installed:

```bash
INSTALL_UV=1 bash scripts/bootstrap_env.sh
```

Windows PowerShell, if uv is already installed:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\bootstrap_env.ps1
```

Windows PowerShell, if uv is not installed:

```powershell
$env:INSTALL_UV = "1"
powershell -ExecutionPolicy Bypass -File scripts\bootstrap_env.ps1
```

The bootstrap script creates `.venv/` via `uv sync`, uses `.python-version` and `uv.lock`, installs `agentic-tabular-ml` in editable mode, and runs an import smoke test for `pandas`, `scikit-learn`, `PyYAML`, and `agentic_tabular_ml`.

The `INSTALL_UV=1` path installs uv into `.tools/bin/` on macOS/Linux or `.tools\bin\` on Windows for this repository and does not modify shell profiles. You can also install uv yourself using the official installer or package manager of your choice.

## Minimal Example

Run the bundled churn example from the repository root:

macOS/Linux:

```bash
.venv/bin/python scripts/inspect_dataset.py --task examples/churn/task.yaml
.venv/bin/python scripts/train_baseline.py --task examples/churn/task.yaml
.venv/bin/python scripts/evaluate_model.py --task examples/churn/task.yaml
.venv/bin/python scripts/render_report.py --task examples/churn/task.yaml
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\inspect_dataset.py --task examples\churn\task.yaml
.\.venv\Scripts\python.exe scripts\train_baseline.py --task examples\churn\task.yaml
.\.venv\Scripts\python.exe scripts\evaluate_model.py --task examples\churn\task.yaml
.\.venv\Scripts\python.exe scripts\render_report.py --task examples\churn\task.yaml
```

Artifacts are written to:

```text
outputs/churn_baseline/
```

Expected artifacts:

- `data_profile.md`
- `leakage_report.md`
- `model_comparison.csv`
- `metrics.json`
- `feature_importance.csv`
- `model_card.md`
- `final_report.md`
- `model.pkl`

## Task Configuration

Use `task.yaml` as the v0.1 specification template. Dataset paths are resolved relative to the task file. Output paths are resolved relative to the current working directory unless `run.output_dir` is absolute.

```yaml
run:
  name: churn_baseline
  output_dir: outputs
  random_seed: 42

data:
  path: churn.csv
  format: csv
  target: churn
  ignore_columns:
    - customer_id

task:
  type: binary_classification

split:
  test_size: 0.25
  stratify: true

modeling:
  positive_label: 1
  selection_metric: roc_auc
```

## Agent Skill Installation

Install the skill into a Codex-compatible workspace:

macOS/Linux:

```bash
bash adapters/codex/install.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File adapters\codex\install.ps1
```

Install the skill into a Claude Code-compatible workspace:

macOS/Linux:

```bash
bash adapters/claude-code/install.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File adapters\claude-code\install.ps1
```

Installers copy `skills/tabular-ml-lab/` into the current workspace by default. Bash installers accept a target workspace path as the first argument. PowerShell installers accept `-WorkspaceRoot`.

The adapter scripts install only the Agent Skill instructions. They do not install Python dependencies. Run the bootstrap script for your platform in this repository before using the workflow scripts.

## Non-Goals

- No Web UI
- No browser or Jupyter control
- No full AutoML search
- No deployment pipeline
- No claim that generated models are production-ready

## License

MIT
