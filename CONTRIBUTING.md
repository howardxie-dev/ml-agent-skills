# Contributing

Thanks for helping improve `ml-agent-skills`.

## Current Contribution Scope

For now, contributions should stay focused on:

- Improving `tabular-ml-lab`.
- Improving documentation.
- Improving tests.
- Improving examples.

The project is not trying to add deep learning, LLM fine-tuning, deployment, monitoring, a Web UI, Notebook control, a full AutoML backend, or a second skill yet.

## Adding or Changing Skills

New skills are not the current priority. If a new skill is proposed later, the minimum bar is:

- Focused scope with clear non-goals.
- `SKILL.md` with a concise `description`.
- References that tell an agent how to use the skill safely.
- Deterministic scripts when scripts are needed.
- Examples that can be run locally.
- Tests for expected behavior.
- An artifact contract if the skill writes output files.

## Development Workflow

From the repository root:

```bash
uv sync
uv run pytest
uv run ml-agent-skills run examples/churn/task.yaml --output outputs/ci-churn
uv run ml-agent-skills run examples/credit_risk/task.yaml --output outputs/ci-credit-risk
```

Do not commit generated model files such as `outputs/model.pkl`.

## Pull Request Expectations

- Keep changes small and scoped.
- Preserve existing artifact names and schemas unless the change explicitly updates the artifact contract.
- Add or update tests for behavior changes.
- Update docs when user-facing behavior changes.
- Avoid new dependencies unless they are necessary and justified.
