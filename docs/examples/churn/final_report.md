# Final Report

## Dataset Summary

- Rows analyzed: 60
- Columns analyzed: 9
- Target: `churn`
- Feature columns used: 7

## Class Balance

- Positive label: `1`
- positive_count: 25
- negative_count: 35
- positive_rate: 0.4167
- majority_class_baseline_accuracy: 0.5833

## Model Results

- Selected model: `logistic_regression`
- Selection metric: `roc_auc`
- average_precision is reported as PR-AUC when probability scores are available.

### Model Comparison

| model | accuracy | precision | recall | f1 | roc_auc | average_precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| logistic_regression | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| random_forest | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

### Final Holdout Metrics

- accuracy: 1.0000
- average_precision: 1.0000
- f1: 1.0000
- precision: 1.0000
- recall: 1.0000
- roc_auc: 1.0000

### Threshold Analysis

See `threshold_report.csv` for precision, recall, f1, and predicted positive rate across thresholds.
The default threshold 0.5 may not be suitable for imbalanced or risk-like tasks.

## Leakage Review

- Leakage policy: `warn`
- No obvious leakage signals were found by the heuristic checks.

## Top Features

| Feature | Importance | Type |
| --- | ---: | --- |
| `num__late_payments` | 0.892365 | absolute_coefficient |
| `num__support_calls` | 0.751544 | absolute_coefficient |
| `cat__contract_type_month_to_month` | 0.736362 | absolute_coefficient |
| `cat__auto_pay_no` | 0.736362 | absolute_coefficient |
| `cat__auto_pay_yes` | 0.731636 | absolute_coefficient |
| `num__monthly_charges` | 0.674499 | absolute_coefficient |
| `cat__contract_type_one_year` | 0.579281 | absolute_coefficient |
| `num__tenure_months` | 0.567240 | absolute_coefficient |
| `cat__internet_service_fiber` | 0.268445 | absolute_coefficient |
| `cat__internet_service_dsl` | 0.197248 | absolute_coefficient |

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
