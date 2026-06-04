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

- accuracy: 0.9233
- average_precision: 0.2926
- f1: 0.2069
- precision: 0.4286
- recall: 0.1364
- roc_auc: 0.7618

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

- Supports CSV binary classification only.
- Uses simple train/test validation, not nested cross-validation.
- Leakage checks are heuristic and require human review.
- Metrics may be unstable for small or non-representative datasets.
