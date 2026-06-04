from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from agentic_tabular_ml.evaluation import evaluate_pipeline, threshold_report_for_pipelines


def make_one_hot_encoder() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def build_preprocessor(x: pd.DataFrame) -> ColumnTransformer:
    numeric_columns = x.select_dtypes(include="number").columns.tolist()
    categorical_columns = [column for column in x.columns if column not in numeric_columns]

    transformers = []
    if numeric_columns:
        transformers.append(
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric_columns,
            )
        )
    if categorical_columns:
        transformers.append(
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", make_one_hot_encoder()),
                    ]
                ),
                categorical_columns,
            )
        )

    if not transformers:
        raise ValueError("No usable feature columns were found.")

    return ColumnTransformer(transformers=transformers)


def candidate_models(random_seed: int) -> dict[str, Any]:
    return {
        "logistic_regression": LogisticRegression(max_iter=1000, random_state=random_seed),
        "random_forest": RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=2,
            random_state=random_seed,
            n_jobs=-1,
        ),
    }


def train_baselines(
    x_train: pd.DataFrame,
    x_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    positive_label: Any,
    random_seed: int,
    selection_metric: str = "roc_auc",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    rows = []
    trained: dict[str, Any] = {}

    for name, model in candidate_models(random_seed).items():
        pipeline = Pipeline(
            steps=[
                ("preprocess", build_preprocessor(x_train)),
                ("model", model),
            ]
        )
        pipeline.fit(x_train, y_train)
        metrics = evaluate_pipeline(pipeline, x_test, y_test, positive_label)
        rows.append({"model": name, **metrics})
        trained[name] = pipeline

    comparison = pd.DataFrame(rows)
    metric = selection_metric if selection_metric in comparison.columns else "f1"
    comparison["_selection_value"] = comparison[metric].fillna(-1)
    comparison = comparison.sort_values(["_selection_value", "model"], ascending=[False, True])

    best_name = str(comparison.iloc[0]["model"])
    best_metrics = comparison.iloc[0].drop(labels=["_selection_value"]).to_dict()
    comparison = comparison.drop(columns=["_selection_value"]).reset_index(drop=True)

    bundle = {
        "selected_model_name": best_name,
        "pipeline": trained[best_name],
        "feature_columns": x_train.columns.tolist(),
        "metrics": best_metrics,
        "selection_metric": metric,
        "threshold_report": threshold_report_for_pipelines(trained, x_test, y_test, positive_label),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    return comparison, bundle
