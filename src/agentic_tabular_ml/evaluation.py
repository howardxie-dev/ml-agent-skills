from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


DEFAULT_THRESHOLDS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
THRESHOLD_REPORT_COLUMNS = [
    "model",
    "threshold",
    "precision",
    "recall",
    "f1",
    "predicted_positive_rate",
]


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
        "average_precision": None,
    }

    if y_score is not None and y_true.nunique(dropna=True) == 2:
        y_true_binary = (y_true == positive_label).astype(int)
        metrics["roc_auc"] = float(roc_auc_score(y_true_binary, y_score))
        metrics["average_precision"] = float(average_precision_score(y_true_binary, y_score))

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


def threshold_report_for_pipeline(
    model_name: str,
    pipeline: Any,
    x_test: pd.DataFrame,
    y_test: pd.Series,
    positive_label: Any,
    thresholds: list[float] | None = None,
) -> pd.DataFrame:
    scores = positive_class_scores(pipeline, x_test, positive_label)
    if scores is None:
        return pd.DataFrame(columns=THRESHOLD_REPORT_COLUMNS)

    threshold_values = thresholds or DEFAULT_THRESHOLDS
    y_true_positive = y_test == positive_label
    score_series = pd.Series(scores, index=y_test.index)

    rows = []
    for threshold in threshold_values:
        y_pred_positive = score_series >= threshold
        rows.append(
            {
                "model": model_name,
                "threshold": float(threshold),
                "precision": float(precision_score(y_true_positive, y_pred_positive, zero_division=0)),
                "recall": float(recall_score(y_true_positive, y_pred_positive, zero_division=0)),
                "f1": float(f1_score(y_true_positive, y_pred_positive, zero_division=0)),
                "predicted_positive_rate": float(y_pred_positive.mean()),
            }
        )

    return pd.DataFrame(rows, columns=THRESHOLD_REPORT_COLUMNS)


def threshold_report_for_pipelines(
    pipelines: dict[str, Any],
    x_test: pd.DataFrame,
    y_test: pd.Series,
    positive_label: Any,
    thresholds: list[float] | None = None,
) -> pd.DataFrame:
    frames = [
        threshold_report_for_pipeline(name, pipeline, x_test, y_test, positive_label, thresholds=thresholds)
        for name, pipeline in pipelines.items()
    ]
    frames = [frame for frame in frames if not frame.empty]
    if not frames:
        return pd.DataFrame(columns=THRESHOLD_REPORT_COLUMNS)
    return pd.concat(frames, ignore_index=True)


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
