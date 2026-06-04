from __future__ import annotations

import json
import pickle
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from agentic_tabular_ml.artifacts import BASE_ARTIFACTS, REQUIRED_ARTIFACTS, missing_artifacts
from agentic_tabular_ml.config import TaskConfig, ensure_output_dir, load_task_config
from agentic_tabular_ml.evaluation import evaluate_pipeline, feature_importance
from agentic_tabular_ml.leakage import detect_leakage_risks
from agentic_tabular_ml.profiling import (
    feature_columns,
    load_csv,
    profile_dataset,
)
from agentic_tabular_ml.reporting import (
    render_data_profile,
    render_final_report,
    render_leakage_report,
    render_model_card,
)
from agentic_tabular_ml.splitting import make_split
from agentic_tabular_ml.training import train_baselines


class LeakagePolicyError(RuntimeError):
    """Raised when high leakage candidates violate the configured workflow policy."""


def high_leakage_risks(leakage_risks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [risk for risk in leakage_risks if risk["severity"] == "high"]


def enforce_leakage_policy(config: TaskConfig, leakage_risks: list[dict[str, Any]]) -> None:
    high_risks = high_leakage_risks(leakage_risks)
    if config.leakage_policy != "fail" or not high_risks:
        return

    columns = ", ".join(str(risk["column"]) for risk in high_risks)
    raise LeakagePolicyError(
        "High leakage candidates detected and leakage_policy=fail; "
        f"stopping before model training. Review or ignore these columns explicitly: {columns}."
    )


def workflow_warnings(
    profile: dict[str, Any],
    leakage_risks: list[dict[str, Any]],
    leakage_policy: str,
) -> list[str]:
    warnings: list[str] = []

    class_balance = profile["class_balance"]
    if class_balance["is_imbalanced"]:
        warnings.append(
            "Class imbalance detected: accuracy may be misleading "
            f"(positive_rate={class_balance['positive_rate']:.4f})."
        )

    high_risks = high_leakage_risks(leakage_risks)
    if high_risks and leakage_policy == "warn":
        columns = ", ".join(str(risk["column"]) for risk in high_risks)
        warnings.append(f"High leakage candidates detected: {columns}.")

    return warnings


def inspect_dataset(config: TaskConfig) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    output_dir = ensure_output_dir(config)
    df = load_csv(str(config.data_path))
    profile = profile_dataset(df, config.target, config.ignore_columns, config.positive_label)
    leakage_risks = detect_leakage_risks(df, config.target, config.ignore_columns)

    (output_dir / "data_profile.md").write_text(render_data_profile(profile), encoding="utf-8")
    (output_dir / "leakage_report.md").write_text(
        render_leakage_report(leakage_risks, config.leakage_policy),
        encoding="utf-8",
    )
    enforce_leakage_policy(config, leakage_risks)
    return profile, leakage_risks


def train_baseline_models(config: TaskConfig) -> tuple[pd.DataFrame, dict[str, Any]]:
    output_dir = ensure_output_dir(config)
    df = load_csv(str(config.data_path))
    features = feature_columns(df, config.target, config.ignore_columns)
    x_train, x_test, y_train, y_test = make_split(
        df=df,
        target=config.target,
        feature_columns=features,
        test_size=config.test_size,
        random_seed=config.random_seed,
        stratify=config.stratify,
    )

    comparison, bundle = train_baselines(
        x_train=x_train,
        x_test=x_test,
        y_train=y_train,
        y_test=y_test,
        positive_label=config.positive_label,
        random_seed=config.random_seed,
        selection_metric=config.selection_metric,
    )
    bundle["task"] = config.raw
    bundle["target"] = config.target

    comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    bundle["threshold_report"].to_csv(output_dir / "threshold_report.csv", index=False)
    with (output_dir / "model.pkl").open("wb") as handle:
        pickle.dump(bundle, handle)
    return comparison, bundle


def evaluate_model(config: TaskConfig) -> tuple[dict[str, float | None], pd.DataFrame]:
    output_dir = ensure_output_dir(config)
    model_path = output_dir / "model.pkl"
    if not model_path.exists():
        raise FileNotFoundError(f"{model_path} does not exist. Run training before evaluation.")

    with model_path.open("rb") as handle:
        bundle = pickle.load(handle)

    df = load_csv(str(config.data_path))
    features = feature_columns(df, config.target, config.ignore_columns)
    _, x_test, _, y_test = make_split(
        df=df,
        target=config.target,
        feature_columns=features,
        test_size=config.test_size,
        random_seed=config.random_seed,
        stratify=config.stratify,
    )

    metrics = evaluate_pipeline(bundle["pipeline"], x_test, y_test, config.positive_label)
    importance = feature_importance(bundle)

    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True), encoding="utf-8")
    importance.to_csv(output_dir / "feature_importance.csv", index=False)
    return metrics, importance


def resolved_task(config: TaskConfig) -> dict[str, Any]:
    return {
        "run": {
            "name": config.run_name,
            "output_dir": str(config.output_dir),
            "random_seed": config.random_seed,
        },
        "data": {
            "path": config.data_path_original,
            "path_resolved": str(config.data_path),
            "format": "csv",
            "target": config.target,
            "ignore_columns": config.ignore_columns,
        },
        "task": {
            "type": config.task_type,
        },
        "leakage_policy": config.leakage_policy,
        "split": {
            "test_size": config.test_size,
            "stratify": config.stratify,
        },
        "modeling": {
            "positive_label": config.positive_label,
            "selection_metric": config.selection_metric,
        },
    }


def write_run_metadata(
    config: TaskConfig,
    profile: dict[str, Any],
    comparison: pd.DataFrame,
    leakage_risks: list[dict[str, Any]],
) -> dict[str, Any]:
    output_dir = ensure_output_dir(config)
    missing = missing_artifacts(output_dir, BASE_ARTIFACTS)
    if missing:
        raise FileNotFoundError(f"Missing required artifacts before manifest: {', '.join(missing)}")

    resolved = resolved_task(config)
    (output_dir / "resolved_task.yaml").write_text(
        yaml.safe_dump(resolved, sort_keys=False),
        encoding="utf-8",
    )

    manifest = {
        "run_name": config.run_name,
        "dataset_path": str(config.data_path),
        "dataset_path_original": config.data_path_original,
        "dataset_path_resolved": str(config.data_path),
        "target": config.target,
        "task_type": config.task_type,
        "leakage_policy": config.leakage_policy,
        "row_count": int(profile["rows"]),
        "column_count": int(profile["columns"]),
        "class_balance": profile["class_balance"],
        "models_trained": [str(model) for model in comparison["model"].tolist()],
        "best_model": str(comparison.iloc[0]["model"]),
        "warnings": workflow_warnings(profile, leakage_risks, config.leakage_policy),
        "artifacts": REQUIRED_ARTIFACTS,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    return manifest


def render_reports(config: TaskConfig) -> tuple[str, str, dict[str, Any]]:
    output_dir = ensure_output_dir(config)

    required_paths = [
        output_dir / "model.pkl",
        output_dir / "metrics.json",
        output_dir / "model_comparison.csv",
        output_dir / "threshold_report.csv",
        output_dir / "feature_importance.csv",
        output_dir / "data_profile.md",
        output_dir / "leakage_report.md",
    ]
    missing = [str(path) for path in required_paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts: {', '.join(missing)}")

    with (output_dir / "model.pkl").open("rb") as handle:
        bundle = pickle.load(handle)
    metrics = json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))
    comparison = pd.read_csv(output_dir / "model_comparison.csv")
    importance = pd.read_csv(output_dir / "feature_importance.csv")

    df = load_csv(str(config.data_path))
    profile = profile_dataset(df, config.target, config.ignore_columns, config.positive_label)
    leakage_risks = detect_leakage_risks(df, config.target, config.ignore_columns)

    model_card = render_model_card(config.raw, bundle, metrics, importance)
    final_report = render_final_report(
        profile,
        leakage_risks,
        comparison,
        metrics,
        importance,
        bundle,
        leakage_policy=config.leakage_policy,
    )

    (output_dir / "model_card.md").write_text(model_card, encoding="utf-8")
    (output_dir / "final_report.md").write_text(final_report, encoding="utf-8")
    manifest = write_run_metadata(config, profile, comparison, leakage_risks)
    return model_card, final_report, manifest


def run_workflow(task_path: str | Path, output_dir: str | Path | None = None) -> Path:
    config = load_task_config(task_path, output_dir=output_dir)
    inspect_dataset(config)
    train_baseline_models(config)
    evaluate_model(config)
    render_reports(config)

    missing = missing_artifacts(config.output_dir)
    if missing:
        raise FileNotFoundError(f"Workflow completed but required artifacts are missing: {', '.join(missing)}")
    return config.output_dir
