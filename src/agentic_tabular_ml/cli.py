from __future__ import annotations

import argparse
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        output_dir = run_workflow(Path(args.task), output_dir=args.output)
        print(f"Wrote workflow artifacts to {output_dir}")
        return 0

    parser.error(f"Unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
