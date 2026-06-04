# Metrics Reference

The workflow reports default-threshold holdout metrics:

- `accuracy`
- `precision`
- `recall`
- `f1`
- `roc_auc`
- `average_precision`

`average_precision` is PR-AUC when probability scores are available.

## Class Balance

Reports include:

- `positive_count`
- `negative_count`
- `positive_rate`
- `majority_class_baseline_accuracy`

Warn when `positive_rate < 0.2` or `positive_rate > 0.8`. In that case, accuracy may be misleading.

## Threshold Report

`threshold_report.csv` includes:

- `model`
- `threshold`
- `precision`
- `recall`
- `f1`
- `predicted_positive_rate`

Thresholds include `0.1` through `0.9`. The default threshold `0.5` may not be suitable for imbalanced or risk-like tasks.
