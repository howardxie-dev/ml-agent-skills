# Model Card

## Intended Use

This model is a local baseline for reproducible tabular machine learning experiments driven by an agent workflow.
It is not production-ready and should not be used for automated decisions without domain review.

## Training Setup

- Task type: `binary_classification`
- Selected model: `logistic_regression`
- Selection metric: `roc_auc`
- Random seed: `42`

## Holdout Metrics

- accuracy: 1.0000
- average_precision: 1.0000
- f1: 1.0000
- precision: 1.0000
- recall: 1.0000
- roc_auc: 1.0000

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

- Supports CSV binary classification only.
- Uses simple train/test validation, not nested cross-validation.
- Leakage checks are heuristic and require human review.
- Metrics may be unstable for small or non-representative datasets.
