from __future__ import annotations

from typing import Any

import pandas as pd
from pandas.api.types import is_numeric_dtype

from agentic_tabular_ml.profiling import feature_columns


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

    duplicate_rows = int(df.duplicated().sum())
    if duplicate_rows > 0:
        risks.append(
            {
                "column": "*",
                "severity": "low",
                "reason": f"Dataset contains {duplicate_rows} duplicate rows.",
            }
        )

    return risks
