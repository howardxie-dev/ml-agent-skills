#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = next(
    (
        parent
        for parent in Path(__file__).resolve().parents
        if (parent / "src" / "agentic_tabular_ml").exists()
    ),
    Path.cwd(),
)
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agentic_tabular_ml.config import load_task_config
from agentic_tabular_ml.workflow import train_baseline_models


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train Logistic Regression and Random Forest baselines.")
    parser.add_argument("--task", required=True, help="Path to task.yaml.")
    parser.add_argument("--output", help="Exact output directory for artifacts.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_task_config(args.task, output_dir=args.output)
    _, bundle = train_baseline_models(config)
    print(f"Selected {bundle['selected_model_name']} and wrote model artifacts to {config.output_dir}")


if __name__ == "__main__":
    main()
