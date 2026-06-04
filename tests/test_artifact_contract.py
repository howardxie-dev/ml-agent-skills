from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from agentic_tabular_ml.artifacts import REQUIRED_ARTIFACTS
from agentic_tabular_ml.workflow import LeakagePolicyError, run_workflow


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHURN_TASK = PROJECT_ROOT / "examples" / "churn" / "task.yaml"
CREDIT_RISK_CSV = PROJECT_ROOT / "examples" / "credit_risk" / "credit_risk.csv"


def test_required_artifacts_and_contract_shapes(tmp_path: Path) -> None:
    output_dir = tmp_path / "contract"
    run_workflow(CHURN_TASK, output_dir=output_dir)

    for artifact in REQUIRED_ARTIFACTS:
        assert (output_dir / artifact).exists(), artifact

    manifest = json.loads((output_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["artifacts"] == REQUIRED_ARTIFACTS
    assert set(manifest["models_trained"]) == {"logistic_regression", "random_forest"}
    assert manifest["dataset_path_original"] == "churn.csv"
    assert Path(manifest["dataset_path_resolved"]).is_absolute()
    assert isinstance(manifest["warnings"], list)

    resolved = yaml.safe_load((output_dir / "resolved_task.yaml").read_text(encoding="utf-8"))
    assert resolved["run"]["output_dir"] == str(output_dir.resolve())
    assert resolved["data"]["path"] == "churn.csv"
    assert Path(resolved["data"]["path_resolved"]).is_absolute()
    assert resolved["data"]["target"] == "churn"

    comparison = pd.read_csv(output_dir / "model_comparison.csv")
    assert {"model", "accuracy", "precision", "recall", "f1", "roc_auc", "average_precision"}.issubset(
        comparison.columns
    )
    assert set(comparison["model"]) == {"logistic_regression", "random_forest"}

    threshold_report = pd.read_csv(output_dir / "threshold_report.csv")
    assert {
        "model",
        "threshold",
        "precision",
        "recall",
        "f1",
        "predicted_positive_rate",
    }.issubset(threshold_report.columns)
    assert set(threshold_report["model"]) == {"logistic_regression", "random_forest"}
    assert {round(value, 1) for value in threshold_report["threshold"]} == {
        0.1,
        0.2,
        0.3,
        0.4,
        0.5,
        0.6,
        0.7,
        0.8,
        0.9,
    }

    final_report = (output_dir / "final_report.md").read_text(encoding="utf-8")
    assert "## Dataset Summary" in final_report
    assert "## Class Balance" in final_report
    assert "## Model Results" in final_report
    assert "## Limitations" in final_report
    assert "default threshold 0.5 may not be suitable" in final_report
    assert "| model | accuracy | precision | recall | f1 | roc_auc | average_precision |" in final_report
    assert "| Feature | Importance | Type |" in final_report


def test_leakage_policy_fail_stops_before_training(tmp_path: Path) -> None:
    task_path = tmp_path / "task.yaml"
    output_dir = tmp_path / "failed"
    task_path.write_text(
        yaml.safe_dump(
            {
                "run": {"name": "credit_risk_leakage_fail", "output_dir": "outputs", "random_seed": 42},
                "data": {
                    "path": str(CREDIT_RISK_CSV),
                    "format": "csv",
                    "target": "defaulted",
                    "ignore_columns": ["application_id"],
                },
                "task": {"type": "binary_classification"},
                "leakage_policy": "fail",
                "split": {"test_size": 0.25, "stratify": True},
                "modeling": {"positive_label": 1, "selection_metric": "roc_auc"},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    with pytest.raises(LeakagePolicyError, match="High leakage candidates detected"):
        run_workflow(task_path, output_dir=output_dir)

    assert (output_dir / "data_profile.md").exists()
    assert (output_dir / "leakage_report.md").exists()
    assert not (output_dir / "model.pkl").exists()
    assert not (output_dir / "model_comparison.csv").exists()

    leakage_report = (output_dir / "leakage_report.md").read_text(encoding="utf-8")
    assert "Leakage policy: `fail`" in leakage_report
    assert "defaulted_reason_code" in leakage_report
