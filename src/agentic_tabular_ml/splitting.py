from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.model_selection import train_test_split


def validate_binary_target(y: pd.Series) -> None:
    values = y.dropna().unique()
    if len(values) != 2:
        raise ValueError(f"binary_classification requires exactly 2 target values; found {len(values)}.")


def make_split(
    df: pd.DataFrame,
    target: str,
    feature_columns: list[str],
    test_size: float,
    random_seed: int,
    stratify: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    validate_binary_target(df[target])
    y = df[target]
    x = df[feature_columns]

    stratify_values: Any = y if stratify and y.value_counts().min() >= 2 else None
    return train_test_split(
        x,
        y,
        test_size=test_size,
        random_state=random_seed,
        stratify=stratify_values,
    )
