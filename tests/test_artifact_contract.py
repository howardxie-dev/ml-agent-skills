from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from agentic_tabular_ml.artifacts import REQUIRED_ARTIFACTS
from agentic_tabular_ml.workflow import run_workflow


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHURN_TASK = PROJECT_ROOT / "examples" / "churn" / "task.yaml"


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
