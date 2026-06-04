from __future__ import annotations

from pathlib import Path
from typing import Iterable


BASE_ARTIFACTS = [
    "data_profile.md",
    "leakage_report.md",
    "model_comparison.csv",
    "metrics.json",
    "threshold_report.csv",
    "feature_importance.csv",
    "model_card.md",
    "final_report.md",
    "model.pkl",
]

METADATA_ARTIFACTS = [
    "run_manifest.json",
    "resolved_task.yaml",
]

REQUIRED_ARTIFACTS = BASE_ARTIFACTS + METADATA_ARTIFACTS


def missing_artifacts(output_dir: Path, artifacts: Iterable[str] = REQUIRED_ARTIFACTS) -> list[str]:
    return [artifact for artifact in artifacts if not (output_dir / artifact).exists()]
