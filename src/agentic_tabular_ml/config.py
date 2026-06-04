from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


SUPPORTED_DATA_FORMATS = {"csv"}
SUPPORTED_TASK_TYPES = {"binary_classification"}
SUPPORTED_LEAKAGE_POLICIES = {"warn", "fail"}


@dataclass(frozen=True)
class TaskConfig:
    raw: dict[str, Any]
    task_path: Path
    run_name: str
    output_dir: Path
    random_seed: int
    data_path_original: str
    data_path: Path
    target: str
    ignore_columns: list[str]
    task_type: str
    leakage_policy: str
    test_size: float
    stratify: bool
    positive_label: Any
    selection_metric: str


def resolve_output_dir(output_dir: str | Path) -> Path:
    path = Path(output_dir).expanduser()
    if path.is_absolute():
        return path.resolve()
    return (Path.cwd() / path).resolve()


def load_task_config(task_path: str | Path, output_dir: str | Path | None = None) -> TaskConfig:
    path = Path(task_path).expanduser().resolve()
    with path.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle) or {}

    run = raw.get("run", {})
    data = raw.get("data", {})
    task = raw.get("task", {})
    split = raw.get("split", {})
    modeling = raw.get("modeling", {})

    run_name = str(run.get("name", path.parent.name or "default_run"))
    if output_dir is not None:
        resolved_output_dir = resolve_output_dir(output_dir)
    else:
        output_root = Path(run.get("output_dir", "outputs")).expanduser()
        if output_root.is_absolute():
            resolved_output_dir = (output_root / run_name).resolve()
        else:
            resolved_output_dir = (Path.cwd() / output_root / run_name).resolve()

    random_seed = int(run.get("random_seed", 42))

    data_format = str(data.get("format", "csv")).lower()
    if data_format not in SUPPORTED_DATA_FORMATS:
        raise ValueError(f"Unsupported data.format={data_format!r}; only csv is supported in v0.1.")

    data_path_value = data.get("path")
    if not data_path_value:
        raise ValueError("task.yaml must define data.path.")
    data_path_original = str(data_path_value)
    data_path = Path(data_path_value).expanduser()
    if not data_path.is_absolute():
        data_path = path.parent / data_path
    data_path = data_path.resolve()
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset file does not exist: {data_path}")

    target = data.get("target")
    if not target:
        raise ValueError("task.yaml must define data.target.")

    ignore_columns = [str(column) for column in data.get("ignore_columns", [])]

    task_type = str(task.get("type", "binary_classification"))
    if task_type not in SUPPORTED_TASK_TYPES:
        raise ValueError(
            f"Unsupported task.type={task_type!r}; only binary_classification is supported in v0.1."
        )

    leakage_policy = str(raw.get("leakage_policy", task.get("leakage_policy", "warn"))).lower()
    if leakage_policy not in SUPPORTED_LEAKAGE_POLICIES:
        allowed = ", ".join(sorted(SUPPORTED_LEAKAGE_POLICIES))
        raise ValueError(f"Unsupported leakage_policy={leakage_policy!r}; expected one of: {allowed}.")

    test_size = float(split.get("test_size", 0.2))
    if not 0 < test_size < 1:
        raise ValueError("split.test_size must be between 0 and 1.")

    positive_label = modeling.get("positive_label", 1)
    selection_metric = str(modeling.get("selection_metric", "roc_auc"))

    return TaskConfig(
        raw=raw,
        task_path=path,
        run_name=run_name,
        output_dir=resolved_output_dir,
        random_seed=random_seed,
        data_path_original=data_path_original,
        data_path=data_path,
        target=str(target),
        ignore_columns=ignore_columns,
        task_type=task_type,
        leakage_policy=leakage_policy,
        test_size=test_size,
        stratify=bool(split.get("stratify", True)),
        positive_label=positive_label,
        selection_metric=selection_metric,
    )


def ensure_output_dir(config: TaskConfig) -> Path:
    config.output_dir.mkdir(parents=True, exist_ok=True)
    return config.output_dir
