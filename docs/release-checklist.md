# Release Checklist

Target release: `v0.2.1`

Use this checklist before publishing a public skill-ready release.

## Automated Checks

- [ ] Run `uv run pytest`.
- [ ] Run `uv run ml-agent-skills run examples/churn/task.yaml --output outputs/ci-churn`.
- [ ] Run `uv run ml-agent-skills run examples/credit_risk/task.yaml --output outputs/ci-credit-risk`.
- [ ] Run YAML/frontmatter validation for `skills/tabular-ml-lab/SKILL.md` and `skills/tabular-ml-lab/agents/openai.yaml`.

## Documentation Checks

- [ ] Check README links.
- [ ] Check `docs/llms.md` links.
- [ ] Confirm `CHANGELOG.md` has a `v0.2.1` section.
- [ ] Confirm install examples pin `v0.2.1`.

## Agent Skill Checks

- [ ] Confirm `skills/tabular-ml-lab/SKILL.md` frontmatter has `name` and `description`.
- [ ] Confirm `skills/tabular-ml-lab/` contains `SKILL.md`, `references/`, `scripts/`, `assets/`, and `agents/openai.yaml`.
- [ ] Confirm `agents/openai.yaml` is valid YAML.
- [ ] Confirm Codex adapters install to `.agents/skills/tabular-ml-lab`.
- [ ] Confirm Claude Code adapters install to `.claude/skills/tabular-ml-lab`.
- [ ] Confirm adapter scripts copy the complete `skills/tabular-ml-lab/` directory.

## Git Checks

- [ ] Confirm no `outputs/model.pkl` file is tracked.
- [ ] Confirm generated `outputs/` artifacts are ignored.
- [ ] Confirm the release tag `v0.2.1` exists before announcing the release.
- [ ] Optional: consider a GitHub tag protection ruleset so release tags remain immutable.

## Optional GitHub Skill Check

- [ ] If `gh skill` is available, run `gh skill publish` or the available validation command.
- [ ] If `gh skill` is unavailable, use the adapter installation path and keep this checklist as the manual validation record.
