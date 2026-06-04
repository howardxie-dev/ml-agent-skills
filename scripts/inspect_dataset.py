#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agentic_tabular_ml.config import ensure_output_dir, load_task_config
from agentic_tabular_ml.profiling import detect_leakage_risks, load_csv, profile_dataset
from agentic_tabular_ml.reporting import render_data_profile, render_leakage_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect a CSV dataset and write profiling artifacts.")
    parser.add_argument("--task", required=True, help="Path to task.yaml.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_task_config(args.task)
    output_dir = ensure_output_dir(config)

    df = load_csv(str(config.data_path))
    profile = profile_dataset(df, config.target, config.ignore_columns)
    leakage_risks = detect_leakage_risks(df, config.target, config.ignore_columns)

    (output_dir / "data_profile.md").write_text(render_data_profile(profile), encoding="utf-8")
    (output_dir / "leakage_report.md").write_text(render_leakage_report(leakage_risks), encoding="utf-8")
    print(f"Wrote profiling artifacts to {output_dir}")


if __name__ == "__main__":
    main()
