#!/usr/bin/env python3
from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agentic_tabular_ml.config import ensure_output_dir, load_task_config
from agentic_tabular_ml.profiling import feature_columns, load_csv
from agentic_tabular_ml.splitting import make_split
from agentic_tabular_ml.training import train_baselines


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train Logistic Regression and Random Forest baselines.")
    parser.add_argument("--task", required=True, help="Path to task.yaml.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_task_config(args.task)
    output_dir = ensure_output_dir(config)

    df = load_csv(str(config.data_path))
    features = feature_columns(df, config.target, config.ignore_columns)
    x_train, x_test, y_train, y_test = make_split(
        df=df,
        target=config.target,
        feature_columns=features,
        test_size=config.test_size,
        random_seed=config.random_seed,
        stratify=config.stratify,
    )

    comparison, bundle = train_baselines(
        x_train=x_train,
        x_test=x_test,
        y_train=y_train,
        y_test=y_test,
        positive_label=config.positive_label,
        random_seed=config.random_seed,
        selection_metric=config.selection_metric,
    )
    bundle["task"] = config.raw
    bundle["target"] = config.target

    comparison.to_csv(output_dir / "model_comparison.csv", index=False)
    with (output_dir / "model.pkl").open("wb") as handle:
        pickle.dump(bundle, handle)

    print(f"Selected {bundle['selected_model_name']} and wrote model artifacts to {output_dir}")


if __name__ == "__main__":
    main()
