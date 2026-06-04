#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agentic_tabular_ml.config import ensure_output_dir, load_task_config
from agentic_tabular_ml.evaluation import evaluate_pipeline, feature_importance
from agentic_tabular_ml.profiling import feature_columns, load_csv
from agentic_tabular_ml.splitting import make_split


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate the selected baseline model on the seeded holdout.")
    parser.add_argument("--task", required=True, help="Path to task.yaml.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_task_config(args.task)
    output_dir = ensure_output_dir(config)

    model_path = output_dir / "model.pkl"
    if not model_path.exists():
        raise FileNotFoundError(f"{model_path} does not exist. Run scripts/train_baseline.py first.")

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
    print(f"Wrote evaluation artifacts to {output_dir}")


if __name__ == "__main__":
    main()
