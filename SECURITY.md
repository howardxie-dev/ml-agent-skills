# Security

`ml-agent-skills` is local-first, but it does run Python scripts in your workspace.

Before installing or running a skill:

- Review the skill files under `skills/`.
- Review scripts under `skills/tabular-ml-lab/scripts/`.
- Prefer installing from a release tag and pinning the version, such as `v0.2.1`.
- Avoid blindly tracking `main` for shared, sensitive, or long-running workflows.
- Do not use sensitive data unless you understand your agent, shell, and connected tool data-sharing settings.

The current flagship skill, `tabular-ml-lab`, is intended for local, reproducible baseline machine learning experiments. It does not provide production deployment, monitoring, access control, or data governance.

## Reporting Security Issues

If you find a security issue, please open a private security advisory on GitHub if available for this repository. If private advisories are not available, open a GitHub issue with minimal reproduction details and avoid including sensitive data, credentials, private datasets, or exploitable payloads.

For general workflow bugs that are not security-sensitive, use a normal GitHub issue.
