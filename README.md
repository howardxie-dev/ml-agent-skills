# agentic-tabular-ml

A portable Agent Skill for reproducible tabular ML workflows.

Compatible with Codex, Claude Code, and Agent Skills compatible tools.

`agentic-tabular-ml` is not a production AutoML platform. It does not provide a SaaS backend, Web UI, notebook control, model deployment, monitoring, or production-readiness guarantees. The project is a local, reproducible workflow package that agents can run from a `task.yaml` file to inspect a CSV dataset, train simple baselines, evaluate a seeded holdout split, and produce reviewable artifacts.

## v0.2 Scope

- CSV input only
- Binary classification only
- Seeded local train/test split
- Baselines: Logistic Regression and RandomForestClassifier
- Dependencies: pandas, scikit-learn, PyYAML
- Environment management: uv, `.python-version`, and `uv.lock`
- CLI output override with `--output`
- Reports include limitations and recommended next steps
- Reports and CLI summaries surface class imbalance and high leakage warnings
- Optional `leakage_policy: warn | fail`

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

## Quick Start

Run the bundled churn example from the repository root:

macOS/Linux:

```bash
uv sync
uv run atm run examples/churn/task.yaml --output outputs/churn
```

Windows PowerShell:

```powershell
uv sync
uv run atm run examples\churn\task.yaml --output outputs\churn
```

Artifacts are written to:

```text
outputs/churn/
```

You can also use the long command name:

```bash
uv run agentic-tabular-ml run examples/churn/task.yaml --output outputs/churn
```

The original staged scripts remain available for agent-controlled step-by-step runs:

```bash
.venv/bin/python scripts/inspect_dataset.py --task examples/churn/task.yaml --output outputs/churn
.venv/bin/python scripts/train_baseline.py --task examples/churn/task.yaml --output outputs/churn
.venv/bin/python scripts/evaluate_model.py --task examples/churn/task.yaml --output outputs/churn
.venv/bin/python scripts/render_report.py --task examples/churn/task.yaml --output outputs/churn
```

## Artifacts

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

See [docs/artifact-contract.md](docs/artifact-contract.md) for the full artifact contract.

Sample churn output is available in [docs/examples/churn/final_report.md](docs/examples/churn/final_report.md). The sample docs omit `model.pkl` because binary model artifacts should be regenerated locally.

`threshold_report.csv` reports precision, recall, f1, and predicted positive rate across default probability thresholds from `0.1` to `0.9`. It is intended to make default-threshold trade-offs easier to review, especially for imbalanced binary classification tasks.

## Task Configuration

Use `task.yaml` as the v0.2 specification template. Dataset paths are resolved relative to the task file. Output paths are resolved relative to the current working directory unless `run.output_dir` is absolute. CLI `--output` is treated as the exact output directory and overrides `run.output_dir/run.name`.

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

leakage_policy: warn

split:
  test_size: 0.25
  stratify: true

modeling:
  positive_label: 1
  selection_metric: roc_auc
```

`leakage_policy` defaults to `warn`. With `warn`, high severity leakage candidates are shown in the CLI summary, `leakage_report.md`, and `final_report.md`, but the workflow continues. With `fail`, high severity leakage candidates stop the workflow before model training. Medium and low severity leakage candidates are reported for review but do not trigger a policy failure.

The workflow also reports class balance using `positive_count`, `negative_count`, `positive_rate`, and `majority_class_baseline_accuracy`. When the positive rate is below `0.2` or above `0.8`, the CLI summary and reports warn that accuracy may be misleading.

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
- No monitoring
- No claim that generated models are production-ready

## License

MIT
