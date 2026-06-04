from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from agentic_tabular_ml.workflow import LeakagePolicyError, run_workflow


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CREDIT_RISK_CSV = PROJECT_ROOT / "examples" / "credit_risk" / "credit_risk.csv"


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
