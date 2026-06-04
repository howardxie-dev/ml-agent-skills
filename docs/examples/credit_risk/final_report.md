# Final Report

## Dataset Summary

- Rows analyzed: 1200
- Columns analyzed: 18
- Target: `defaulted`
- Feature columns used: 15

## Class Balance

- Positive label: `1`
- positive_count: 90
- negative_count: 1110
- positive_rate: 0.0750
- majority_class_baseline_accuracy: 0.9250
- Class imbalance warning: accuracy may be misleading because the target distribution is highly skewed.

## Model Results

- Selected model: `logistic_regression`
- Selection metric: `roc_auc`
- average_precision is reported as PR-AUC when probability scores are available.

### Model Comparison

| model | accuracy | precision | recall | f1 | roc_auc | average_precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| logistic_regression | 0.9233 | 0.4286 | 0.1364 | 0.2069 | 0.7618 | 0.2926 |
| random_forest | 0.9267 | 0.0000 | 0.0000 | 0.0000 | 0.7110 | 0.2975 |

### Final Holdout Metrics

- accuracy: 0.9233
- average_precision: 0.2926
- f1: 0.2069
- precision: 0.4286
- recall: 0.1364
- roc_auc: 0.7618

### Threshold Analysis

See `threshold_report.csv` for precision, recall, f1, and predicted positive rate across thresholds.
The default threshold 0.5 may not be suitable for imbalanced or risk-like tasks.

## Leakage Review

- Leakage policy: `warn`
- No obvious leakage signals were found by the heuristic checks.

## Top Features

| Feature | Importance | Type |
| --- | ---: | --- |
| `num__credit_score` | 0.878353 | absolute_coefficient |
| `cat__state_WA` | 0.756304 | absolute_coefficient |
| `cat__state_AZ` | 0.739223 | absolute_coefficient |
| `cat__state_FL` | 0.672149 | absolute_coefficient |
| `cat__application_channel_mobile_app` | 0.636927 | absolute_coefficient |
| `cat__application_channel_broker` | 0.608930 | absolute_coefficient |
| `num__debt_to_income` | 0.547436 | absolute_coefficient |
| `cat__state_OH` | 0.517594 | absolute_coefficient |
| `cat__loan_purpose_small_business` | 0.481270 | absolute_coefficient |
| `cat__loan_purpose_home_improvement` | 0.458420 | absolute_coefficient |

## Limitations

- This is a reproducible local baseline workflow, not a production AutoML system.
- Only CSV binary classification is supported.
- The split is a single seeded holdout; results can vary with dataset size and class balance.
- Accuracy may be misleading for imbalanced targets; review recall, precision, average_precision, and threshold trade-offs.
- Feature importance is model-specific and should be interpreted cautiously.
- No deployment, monitoring, fairness, privacy, or business impact validation is included.

## Recommended Next Steps

- Review leakage warnings and remove invalid predictors before trusting metrics.
- Add domain-specific validation and stronger train/validation/test or cross-validation protocols.
- Compare against business-relevant thresholds, costs, and calibration requirements.
- Inspect errors by segment before considering any production workflow.
