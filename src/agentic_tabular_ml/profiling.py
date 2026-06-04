from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
from pandas.api.types import is_numeric_dtype


@dataclass(frozen=True)
class ColumnProfile:
    name: str
    dtype: str
    missing_count: int
    missing_rate: float
    unique_count: int
    unique_rate: float


def load_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def feature_columns(df: pd.DataFrame, target: str, ignore_columns: list[str] | None = None) -> list[str]:
    ignored = set(ignore_columns or [])
    return [column for column in df.columns if column != target and column not in ignored]


def class_balance(target_values: pd.Series, positive_label: Any) -> dict[str, Any]:
    total = int(len(target_values))
    positive_count = int((target_values == positive_label).sum())
    negative_count = int(total - positive_count)
    positive_rate = float(positive_count / total) if total else 0.0
    majority_class_baseline_accuracy = float(max(positive_count, negative_count) / total) if total else 0.0

    return {
        "positive_label": positive_label,
        "positive_count": positive_count,
        "negative_count": negative_count,
        "positive_rate": positive_rate,
        "majority_class_baseline_accuracy": majority_class_baseline_accuracy,
        "is_imbalanced": bool(total > 0 and (positive_rate < 0.2 or positive_rate > 0.8)),
    }


def profile_dataset(
    df: pd.DataFrame,
    target: str,
    ignore_columns: list[str] | None = None,
    positive_label: Any = 1,
) -> dict[str, Any]:
    if target not in df.columns:
        raise ValueError(f"Target column {target!r} is not present in the dataset.")

    rows = int(len(df))
    columns = []
    for column in df.columns:
        missing_count = int(df[column].isna().sum())
        unique_count = int(df[column].nunique(dropna=True))
        columns.append(
            ColumnProfile(
                name=column,
                dtype=str(df[column].dtype),
                missing_count=missing_count,
                missing_rate=float(missing_count / rows) if rows else 0.0,
                unique_count=unique_count,
                unique_rate=float(unique_count / rows) if rows else 0.0,
            )
        )

    target_counts = df[target].value_counts(dropna=False).to_dict()
    features = feature_columns(df, target, ignore_columns)

    return {
        "rows": rows,
        "columns": int(len(df.columns)),
        "target": target,
        "ignored_columns": list(ignore_columns or []),
        "feature_columns": features,
        "column_profiles": columns,
        "target_distribution": {str(key): int(value) for key, value in target_counts.items()},
        "class_balance": class_balance(df[target], positive_label),
        "duplicate_rows": int(df.duplicated().sum()),
    }


def detect_leakage_risks(
    df: pd.DataFrame,
    target: str,
    ignore_columns: list[str] | None = None,
    high_corr_threshold: float = 0.98,
) -> list[dict[str, Any]]:
    if target not in df.columns:
        raise ValueError(f"Target column {target!r} is not present in the dataset.")

    risks: list[dict[str, Any]] = []
    rows = len(df)
    features = feature_columns(df, target, ignore_columns)

    for column in features:
        lower_name = column.lower()
        if target.lower() in lower_name:
            risks.append(
                {
                    "column": column,
                    "severity": "high",
                    "reason": "Feature name contains the target name.",
                }
            )

        unique_rate = float(df[column].nunique(dropna=True) / rows) if rows else 0.0
        is_identifier_like = any(token in lower_name for token in ("id", "uuid", "key"))
        if rows >= 10 and unique_rate > 0.95 and (is_identifier_like or not is_numeric_dtype(df[column])):
            risks.append(
                {
                    "column": column,
                    "severity": "medium",
                    "reason": "Column is almost unique per row and may be an identifier.",
                }
            )

    numeric = df[features + [target]].select_dtypes(include="number")
    if target in numeric.columns:
        correlations = numeric.corr(numeric_only=True)[target].drop(labels=[target], errors="ignore")
        for column, value in correlations.dropna().items():
            if abs(float(value)) >= high_corr_threshold:
                risks.append(
                    {
                        "column": column,
                        "severity": "high",
                        "reason": f"Absolute correlation with target is {float(value):.3f}.",
                    }
                )

    if df.duplicated().sum() > 0:
        risks.append(
            {
                "column": "*",
                "severity": "low",
                "reason": f"Dataset contains {int(df.duplicated().sum())} duplicate rows.",
            }
        )

    return risks
