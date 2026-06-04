# Reporting Reference

When reporting results to a user:

- Use actual artifact contents from the output directory.
- Mention the output directory.
- Mention the selected model.
- Include key holdout metrics.
- Mention generated artifacts.
- Surface warnings from `run_manifest.json`.
- Call out class imbalance and high leakage warnings when present.
- State that results are local baseline experiment results, not production validation.

Do not invent metrics, reports, warnings, or model behavior.

If metrics look unusually strong, note likely explanations such as leakage, small sample size, or an easy synthetic example.
