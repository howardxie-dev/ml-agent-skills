from __future__ import annotations

import json
from pathlib import Path

from agentic_tabular_ml.artifacts import REQUIRED_ARTIFACTS
from agentic_tabular_ml.cli import main


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHURN_TASK = PROJECT_ROOT / "examples" / "churn" / "task.yaml"


def test_churn_workflow_runs_end_to_end(tmp_path: Path, capsys) -> None:
    output_dir = tmp_path / "churn"

    exit_code = main(["run", str(CHURN_TASK), "--output", str(output_dir)])

    assert exit_code == 0
    captured = capsys.readouterr()
    assert "Workflow completed successfully." in captured.out
    assert "Output directory:" in captured.out
    assert "Best model:" in captured.out
    assert "Key metrics:" in captured.out
    assert "Generated artifacts:" in captured.out
    assert "Warnings:" in captured.out

    for artifact in REQUIRED_ARTIFACTS:
        assert (output_dir / artifact).exists(), artifact

    manifest = json.loads((output_dir / "run_manifest.json").read_text(encoding="utf-8"))
    assert manifest["run_name"] == "churn_baseline"
    assert manifest["target"] == "churn"
    assert manifest["task_type"] == "binary_classification"
    assert manifest["row_count"] > 0
    assert manifest["column_count"] > 0
