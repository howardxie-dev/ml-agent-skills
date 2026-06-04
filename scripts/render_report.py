#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agentic_tabular_ml.config import ensure_output_dir, load_task_config
from agentic_tabular_ml.profiling import detect_leakage_risks, load_csv, profile_dataset
from agentic_tabular_ml.reporting import render_final_report, render_model_card


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render model card and final report artifacts.")
    parser.add_argument("--task", required=True, help="Path to task.yaml.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_task_config(args.task)
    output_dir = ensure_output_dir(config)

    model_path = output_dir / "model.pkl"
    metrics_path = output_dir / "metrics.json"
    comparison_path = output_dir / "model_comparison.csv"
    importance_path = output_dir / "feature_importance.csv"

    required = [model_path, metrics_path, comparison_path, importance_path]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts: {', '.join(missing)}")

    with model_path.open("rb") as handle:
        bundle = pickle.load(handle)
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    comparison = pd.read_csv(comparison_path)
    importance = pd.read_csv(importance_path)

    df = load_csv(str(config.data_path))
    profile = profile_dataset(df, config.target, config.ignore_columns)
    leakage_risks = detect_leakage_risks(df, config.target, config.ignore_columns)

    model_card = render_model_card(config.raw, bundle, metrics, importance)
    final_report = render_final_report(profile, leakage_risks, comparison, metrics, importance, bundle)

    (output_dir / "model_card.md").write_text(model_card, encoding="utf-8")
    (output_dir / "final_report.md").write_text(final_report, encoding="utf-8")
    print(f"Wrote report artifacts to {output_dir}")


if __name__ == "__main__":
    main()
