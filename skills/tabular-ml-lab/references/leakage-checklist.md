# Leakage Checklist

Leakage checks are heuristic and require human review.

## Policy

`leakage_policy` supports:

- `warn`: default. Continue the workflow and surface high leakage warnings in CLI summary, `leakage_report.md`, and `final_report.md`.
- `fail`: stop before training if high severity candidates are detected.

Medium and low severity candidates are reported for review but do not trigger a policy failure.

## High Severity Examples

- Feature name contains the target name.
- Numeric feature has near-perfect absolute correlation with the target.
- Any post-outcome or label-derived field identified by domain context.

## Review Rule

If high leakage is present, do not trust model metrics until the columns are removed or explicitly ignored with a clear reason.
