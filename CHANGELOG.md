# Changelog

## Unreleased

No unreleased changes yet.

## v0.2.1

First public skill-ready release with discoverability docs, routing prompts, report presentation polish, and release checklist.

- Improved README first-screen positioning for LLM coding agents, Codex, Claude Code, Agent Skills, and reproducible machine learning workflows.
- Added clearer "Why this exists", "Ask your agent", Security note, and recommended GitHub topics.
- Added LLM/RAG crawler-oriented docs in `docs/llms.md`.
- Added guide: `docs/guides/use-llm-agents-for-machine-learning.md`.
- Added guide: `docs/guides/avoid-data-leakage-with-llm-agents.md`.
- Added manual skill routing prompts in `evals/skill-routing-prompts.md`.
- Improved Markdown table rendering for generated reports without adding table-formatting dependencies.
- Updated sample final reports and model cards for churn and credit risk examples.

## v0.2.0

- Renamed the repository to `ml-agent-skills`.
- Organized the current flagship skill under `skills/tabular-ml-lab/`.
- Added portable skill resources: `SKILL.md`, references, scripts, and assets.
- Added CLI entry points:
  - `uv run atm run ...`
  - `uv run ml-agent-skills run ...`
- Supported local CSV binary classification workflows.
- Added data profiling, leakage checks, seeded holdout splitting, Logistic Regression baseline, and RandomForest baseline.
- Added `leakage_policy: warn | fail`.
- Added class balance reporting and class imbalance warnings.
- Added `average_precision` and `threshold_report.csv`.
- Added model comparison, feature importance, model card, final report, run manifest, and resolved task artifacts.
- Added churn and credit risk examples.
- Added Codex and Claude Code adapter installers.

The generated baseline models are local experiment artifacts and are not production-ready.
