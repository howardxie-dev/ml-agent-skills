# ml-agent-skills

Languages: [English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

A multi-skill repository for local ML agent workflows.

The repository currently ships one runnable skill: `tabular-ml-lab`. It provides a local, reproducible CSV binary classification baseline workflow that agents can run from a `task.yaml` file.

`ml-agent-skills` is not a production AutoML platform. It does not provide a SaaS backend, Web UI, notebook control, model deployment, monitoring, or production-readiness guarantees.

## Repository Layout

```text
skills/
  tabular-ml-lab/
    SKILL.md
    references/
    scripts/
    assets/
src/
  agentic_tabular_ml/
examples/
docs/
adapters/
tests/
```

## Current Skill

`tabular-ml-lab` supports:

- CSV input only
- Binary classification only
- Seeded local train/test split
- Baselines: Logistic Regression and RandomForestClassifier
- Leakage screening with `leakage_policy: warn | fail`
- Class balance warnings when accuracy may be misleading
- Holdout metrics, average precision, threshold analysis, feature importance, model card, and final report

## Install

This project uses uv to manage the Python environment.

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest
```

## Quick Start

Run the bundled churn example from the repository root:

```bash
uv run atm run examples/churn/task.yaml --output outputs/churn
```

You can also use the project command name:

```bash
uv run ml-agent-skills run examples/churn/task.yaml --output outputs/churn
```

Artifacts are written to the exact output directory passed with `--output`.

## Artifacts

Every complete `tabular-ml-lab` run must generate:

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

`threshold_report.csv` reports precision, recall, f1, and predicted positive rate across default probability thresholds from `0.1` to `0.9`. It is intended to make default-threshold trade-offs easier to review, especially for imbalanced binary classification tasks.

## Task Configuration

Dataset paths are resolved relative to the task file. Output paths are resolved relative to the current working directory unless `run.output_dir` is absolute. CLI `--output` is treated as the exact output directory and overrides `run.output_dir/run.name`.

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

The workflow reports class balance using `positive_count`, `negative_count`, `positive_rate`, and `majority_class_baseline_accuracy`. When the positive rate is below `0.2` or above `0.8`, the CLI summary and reports warn that accuracy may be misleading.

## Skill Installation

Install the `tabular-ml-lab` skill into a Codex-compatible workspace:

```bash
bash adapters/codex/install.sh /path/to/workspace
```

Install the skill into a Claude Code-compatible workspace:

```bash
bash adapters/claude-code/install.sh /path/to/workspace
```

PowerShell installers are also available:

```powershell
powershell -ExecutionPolicy Bypass -File adapters\codex\install.ps1 -WorkspaceRoot C:\path\to\workspace
powershell -ExecutionPolicy Bypass -File adapters\claude-code\install.ps1 -WorkspaceRoot C:\path\to\workspace
```

The adapter scripts copy only `skills/tabular-ml-lab/`. Python dependencies are managed by this repository's `pyproject.toml` and `uv.lock`.

## Non-Goals

- No Web UI
- No browser or Jupyter control
- No full AutoML search
- No deployment pipeline
- No monitoring
- No claim that generated models are production-ready

## License

MIT
