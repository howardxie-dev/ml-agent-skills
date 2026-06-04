from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score


def positive_class_scores(pipeline: Any, x: pd.DataFrame, positive_label: Any) -> list[float] | None:
    if not hasattr(pipeline, "predict_proba"):
        return None

    classes = list(pipeline.named_steps["model"].classes_)
    if positive_label not in classes:
        raise ValueError(f"positive_label={positive_label!r} is not in model classes: {classes!r}.")

    positive_index = classes.index(positive_label)
    probabilities = pipeline.predict_proba(x)
    return probabilities[:, positive_index].tolist()


def evaluate_predictions(
    y_true: pd.Series,
    y_pred: list[Any],
    y_score: list[float] | None,
    positive_label: Any,
) -> dict[str, float | None]:
    metrics: dict[str, float | None] = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, pos_label=positive_label, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, pos_label=positive_label, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, pos_label=positive_label, zero_division=0)),
        "roc_auc": None,
    }

    if y_score is not None and y_true.nunique(dropna=True) == 2:
        metrics["roc_auc"] = float(roc_auc_score(y_true, y_score))

    return metrics


def evaluate_pipeline(
    pipeline: Any,
    x_test: pd.DataFrame,
    y_test: pd.Series,
    positive_label: Any,
) -> dict[str, float | None]:
    predictions = pipeline.predict(x_test).tolist()
    scores = positive_class_scores(pipeline, x_test, positive_label)
    return evaluate_predictions(y_test, predictions, scores, positive_label)


def feature_importance(bundle: dict[str, Any], max_rows: int | None = None) -> pd.DataFrame:
    pipeline = bundle["pipeline"]
    model = pipeline.named_steps["model"]
    preprocess = pipeline.named_steps["preprocess"]
    feature_names = preprocess.get_feature_names_out()

    if hasattr(model, "feature_importances_"):
        values = model.feature_importances_
        importance_type = "gini_importance"
    elif hasattr(model, "coef_"):
        values = abs(model.coef_[0])
        importance_type = "absolute_coefficient"
    else:
        return pd.DataFrame(columns=["feature", "importance", "importance_type"])

    frame = pd.DataFrame(
        {
            "feature": feature_names,
            "importance": values,
            "importance_type": importance_type,
        }
    ).sort_values("importance", ascending=False)

    if max_rows is not None:
        frame = frame.head(max_rows)

    return frame.reset_index(drop=True)
