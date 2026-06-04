# Avoid Data Leakage with LLM Agents

LLM coding agents can move quickly through a machine learning task. That speed is useful, but it also makes it easy to train a misleading model if the agent skips data profiling or leakage checks.

This guide explains how `tabular-ml-lab` helps review leakage risks before trusting metrics.

## Why 1.0 Metrics Can Be a Dangerous Signal

Perfect-looking metrics are not always good news.

In small or synthetic examples, a score of `1.0` can happen for innocent reasons. But in real tabular machine learning work, perfect accuracy, precision, recall, f1, or ROC-AUC should trigger a review. The model may have learned a field that directly contains the answer or only exists after the outcome is known.

That is data leakage.

## Credit Risk Dogfood Example

The `credit_risk` dogfood run initially included a post-outcome field named `defaulted_reason_code`.

That field describes why a borrower defaulted. It is not available when the model is supposed to predict whether a borrower will default. If it enters training, the model can learn the answer from information that would not exist at prediction time.

In the first run, both baseline models appeared to score `1.0`. The workflow flagged `defaulted_reason_code` as a high severity leakage candidate before the result was trusted.

## Why Post-Outcome Fields Must Not Enter Training

Post-outcome fields and result fields can make evaluation look excellent while producing a model that cannot work in the real decision flow.

Examples include:

- default reason after a loan has defaulted
- cancellation reason after churn has happened
- claim payout amount after fraud has been confirmed
- manually reviewed status after a label has been assigned
- any feature derived from the target label

These fields should usually be removed from feature columns or added to `ignore_columns`.

## How leakage_policy Helps

`tabular-ml-lab` supports:

```yaml
leakage_policy: warn
```

and:

```yaml
leakage_policy: fail
```

With `warn`, high severity leakage candidates are shown in the CLI summary, `leakage_report.md`, and `final_report.md`, but the workflow continues.

With `fail`, high severity leakage candidates stop the workflow before model training. This is useful when you want the agent to refuse to train if obvious leakage is detected.

Medium and low severity leakage candidates are reported for review but do not trigger a policy failure.

## How ignore_columns Fixes the Credit Risk Example

The corrected credit risk task excludes both the identifier and the post-outcome field:

```yaml
data:
  path: credit_risk.csv
  format: csv
  target: defaulted
  ignore_columns:
    - application_id
    - defaulted_reason_code
```

After adding `defaulted_reason_code` to `ignore_columns`, the workflow returned to realistic baseline metrics and the final report no longer looked leakage-dominated.

## Recommended Agent Prompt

```text
Use tabular-ml-lab to inspect this CSV task before training. Check leakage risks, explain any high severity candidates, and do not trust metrics until post-outcome fields are removed or ignored.
```

## Practical Rule

If a feature would not be available at the time a prediction is made, it should not be used for model training.
