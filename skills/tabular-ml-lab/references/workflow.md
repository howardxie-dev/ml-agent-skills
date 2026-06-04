# Workflow Reference

## Full Run

Run from the `ml-agent-skills` repository root:

```bash
uv run atm run path/to/task.yaml --output path/to/output_dir
```

The CLI writes all artifacts to the exact output directory passed with `--output`.

## Staged Run

Use staged scripts only when debugging or when a user asks to inspect a phase separately:

```bash
uv run python skills/tabular-ml-lab/scripts/inspect_dataset.py --task path/to/task.yaml --output path/to/output_dir
uv run python skills/tabular-ml-lab/scripts/train_baseline.py --task path/to/task.yaml --output path/to/output_dir
uv run python skills/tabular-ml-lab/scripts/evaluate_model.py --task path/to/task.yaml --output path/to/output_dir
uv run python skills/tabular-ml-lab/scripts/render_report.py --task path/to/task.yaml --output path/to/output_dir
```

Do not skip inspection and train directly unless the user is deliberately debugging that specific phase.

## Stop Conditions

Stop and report the error if:

- The dataset file is missing.
- The target column is missing.
- `task.type` is unsupported.
- `leakage_policy: fail` finds high severity leakage candidates.

## Verification

For code changes, run:

```bash
uv run pytest
uv run atm run examples/churn/task.yaml --output outputs/ci-churn
```

For credit-risk warning behavior, also run:

```bash
uv run atm run examples/credit_risk/task.yaml --output outputs/ci-credit-risk
```
