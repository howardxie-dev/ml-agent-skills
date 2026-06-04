# Use LLM Agents for Machine Learning

## Problem

LLM coding agents are good at reading files, editing code, running commands, and summarizing artifacts. But machine learning workflows can become unreliable when an agent improvises every step.

Common problems include:

- skipping data profiling
- training before checking leakage
- trusting accuracy on imbalanced targets
- forgetting to compare baselines
- failing to write model cards or reports
- mixing one-off notebook logic with reproducible project code

Users often ask how to use LLM agents for machine learning. The safest answer is not to ask the LLM to become the model. The better answer is to make the LLM follow a fixed workflow.

## Recommended Approach

Use the LLM as a workflow agent:

1. Give the agent a task file.
2. Make the agent run deterministic scripts.
3. Require data profiling and leakage checks before training.
4. Train simple, auditable baselines.
5. Evaluate with holdout metrics and threshold trade-offs.
6. Generate model cards and reports.
7. Summarize only from generated artifacts.

This is what `ml-agent-skills` is designed for. It gives Codex, Claude Code, and other LLM coding agents an Agent Skill that constrains the workflow.

## Why Not Use LLM as the Final Model

For tabular prediction, an LLM should not directly replace a traditional machine learning model.

LLMs do not provide the same guarantees as trained estimators on structured prediction tasks. They can be expensive, inconsistent, hard to calibrate, and difficult to evaluate with standard holdout metrics.

For this repo, the LLM is not the classifier. The LLM is the operator that runs a reproducible workflow around traditional baselines such as Logistic Regression and RandomForestClassifier.

## How tabular-ml-lab Helps

`tabular-ml-lab` is the flagship skill in `ml-agent-skills`.

It helps an LLM agent run:

- data profiling
- leakage checks
- class balance analysis
- baseline training
- model comparison
- metrics export
- threshold report generation
- feature importance review
- model card generation
- final report generation

The workflow is driven by `task.yaml`, so the same task can be rerun by a human, Codex, Claude Code, or another compatible agent.

## Quick Start

Install dependencies:

```bash
uv sync
```

Run the churn example:

```bash
uv run ml-agent-skills run examples/churn/task.yaml --output outputs/churn
```

Or use the short command:

```bash
uv run atm run examples/churn/task.yaml --output outputs/churn
```

Ask your agent:

```text
Use tabular-ml-lab to run a reproducible machine learning workflow on examples/churn/task.yaml. Summarize the best model, metrics, leakage checks, class balance, generated artifacts, and limitations.
```

## Outputs

A complete run writes:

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

The important review artifacts are the profile, leakage report, model comparison, metrics, threshold report, model card, and final report.

## Dogfood Example

The `credit_risk` example demonstrates why workflow discipline matters.

The first prepared task included `defaulted_reason_code`, a post-outcome field. Both baseline models appeared to score `1.0`, which looked perfect but was a dangerous signal. The leakage check flagged the field as high severity because it contained information that would not be available at prediction time.

After adding `defaulted_reason_code` to `ignore_columns`, the metrics returned to a more realistic baseline. The final run also showed class imbalance: the positive default rate was only 7.5%, so accuracy alone was not enough to understand model quality.

This is the intended use of LLM agents for machine learning: use the agent to run the workflow, but require reviewable data profiling, leakage checks, metrics, threshold reports, model cards, and final reports before trusting a result.

## Limitations

`ml-agent-skills` is intentionally scoped.

It does not provide:

- production AutoML
- a Web UI
- Jupyter control
- deployment
- monitoring
- full model search
- a claim that generated models are production-ready

The goal is to make LLM agents more useful and safer as machine learning workflow operators, not to replace the machine learning modeling process itself.
