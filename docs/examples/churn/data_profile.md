# Data Profile

- Rows: 60
- Columns: 9
- Target: `churn`
- Ignored columns: customer_id
- Duplicate rows: 0

## Target Distribution

- `0`: 35
- `1`: 25

## Class Balance

- Positive label: `1`
- positive_count: 25
- negative_count: 35
- positive_rate: 0.4167
- majority_class_baseline_accuracy: 0.5833

## Columns

| Column | Type | Missing | Missing Rate | Unique |
|---|---:|---:|---:|---:|
| `customer_id` | str | 0 | 0.0% | 60 |
| `tenure_months` | int64 | 0 | 0.0% | 51 |
| `monthly_charges` | float64 | 0 | 0.0% | 60 |
| `contract_type` | str | 0 | 0.0% | 3 |
| `internet_service` | str | 0 | 0.0% | 3 |
| `support_calls` | int64 | 0 | 0.0% | 8 |
| `late_payments` | int64 | 0 | 0.0% | 4 |
| `auto_pay` | str | 0 | 0.0% | 2 |
| `churn` | int64 | 0 | 0.0% | 2 |
