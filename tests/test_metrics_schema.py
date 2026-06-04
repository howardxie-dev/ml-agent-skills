from __future__ import annotations

import json
from pathlib import Path

from agentic_tabular_ml.workflow import run_workflow


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHURN_TASK = PROJECT_ROOT / "examples" / "churn" / "task.yaml"
METRIC_KEYS = {"accuracy", "precision", "recall", "f1", "roc_auc", "average_precision"}


def test_metrics_json_schema(tmp_path: Path) -> None:
    output_dir = tmp_path / "metrics"
    run_workflow(CHURN_TASK, output_dir=output_dir)

    metrics = json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))

    assert METRIC_KEYS.issubset(metrics)
    for value in metrics.values():
        assert value is None or isinstance(value, int | float)
