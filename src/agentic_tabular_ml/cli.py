from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agentic_tabular_ml.workflow import run_workflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atm",
        description="Run reproducible local tabular ML workflows.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run the full tabular ML workflow.")
    run_parser.add_argument("task", help="Path to task.yaml.")
    run_parser.add_argument(
        "--output",
        help="Exact output directory for artifacts. Overrides run.output_dir/run.name from task.yaml.",
    )
    return parser


def _format_metric(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, int | float):
        return f"{value:.4f}"
    return str(value)


def render_success_summary(output_dir: Path) -> str:
    manifest = json.loads((output_dir / "run_manifest.json").read_text(encoding="utf-8"))
    metrics = json.loads((output_dir / "metrics.json").read_text(encoding="utf-8"))
    metric_order = ["accuracy", "precision", "recall", "f1", "roc_auc", "average_precision"]

    lines = [
        "Workflow completed successfully.",
        f"Output directory: {output_dir}",
        f"Best model: {manifest.get('best_model', 'unknown')}",
        "Key metrics:",
    ]
    for metric in metric_order:
        if metric in metrics:
            lines.append(f"- {metric}: {_format_metric(metrics[metric])}")

    lines.extend(["Generated artifacts:"])
    for artifact in manifest.get("artifacts", []):
        lines.append(f"- {artifact}")

    lines.append("Warnings:")
    warnings = manifest.get("warnings", [])
    if warnings:
        for warning in warnings:
            lines.append(f"- {warning}")
    else:
        lines.append("- None")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        try:
            output_dir = run_workflow(Path(args.task), output_dir=args.output)
        except Exception as exc:
            print(f"Workflow failed: {exc}", file=sys.stderr)
            return 1

        print(render_success_summary(output_dir))
        return 0

    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
