from __future__ import annotations

from numbers import Number
from typing import Any

import pandas as pd
from pandas.api.types import is_numeric_dtype


def _markdown_cell(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, Number) and not isinstance(value, bool):
        if isinstance(value, int):
            return str(value)
        return f"{float(value):.4f}"
    return str(value).replace("|", "\\|").replace("\n", " ")


def markdown_table(
    headers: list[str],
    rows: list[list[Any]],
    alignments: list[str] | None = None,
) -> str:
    if not rows:
        return "No rows."

    alignments = alignments or ["left"] * len(headers)
    separators = []
    for alignment in alignments:
        if alignment == "right":
            separators.append("---:")
        elif alignment == "center":
            separators.append(":---:")
        else:
            separators.append("---")

    lines = [
        "| " + " | ".join(str(header) for header in headers) + " |",
        "| " + " | ".join(separators) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_markdown_cell(value) for value in row) + " |")
    return "\n".join(lines)


def dataframe_to_markdown(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "No rows."

    headers = [str(column) for column in frame.columns.tolist()]
    rows = [list(row) for row in frame.itertuples(index=False, name=None)]
    alignments = ["right" if is_numeric_dtype(frame[column]) else "left" for column in frame.columns]
    return markdown_table(headers, rows, alignments)


def _render_class_balance_lines(class_balance: dict[str, Any]) -> list[str]:
    lines = [
        f"- Positive label: `{class_balance['positive_label']}`",
        f"- positive_count: {class_balance['positive_count']}",
        f"- negative_count: {class_balance['negative_count']}",
        f"- positive_rate: {class_balance['positive_rate']:.4f}",
        f"- majority_class_baseline_accuracy: {class_balance['majority_class_baseline_accuracy']:.4f}",
    ]
    if class_balance["is_imbalanced"]:
        lines.append(
            "- Class imbalance warning: accuracy may be misleading because the target distribution is highly skewed."
        )
    return lines


def render_data_profile(profile: dict[str, Any]) -> str:
    lines = [
        "# Data Profile",
        "",
        f"- Rows: {profile['rows']}",
        f"- Columns: {profile['columns']}",
        f"- Target: `{profile['target']}`",
        f"- Ignored columns: {', '.join(profile['ignored_columns']) or 'None'}",
        f"- Duplicate rows: {profile['duplicate_rows']}",
        "",
        "## Target Distribution",
        "",
    ]
    for label, count in profile["target_distribution"].items():
        lines.append(f"- `{label}`: {count}")

    lines.extend(["", "## Class Balance", ""])
    lines.extend(_render_class_balance_lines(profile["class_balance"]))

    column_rows = []
    for column in profile["column_profiles"]:
        column_rows.append(
            [
                f"`{column.name}`",
                column.dtype,
                column.missing_count,
                f"{column.missing_rate:.1%}",
                column.unique_count,
            ]
        )
    lines.extend(
        [
            "",
            "## Columns",
            "",
            markdown_table(
                ["Column", "Type", "Missing", "Missing Rate", "Unique"],
                column_rows,
                ["left", "left", "right", "right", "right"],
            ),
        ]
    )
    lines.append("")
    return "\n".join(lines)


def render_leakage_report(risks: list[dict[str, Any]], leakage_policy: str = "warn") -> str:
    high_risks = [risk for risk in risks if risk["severity"] == "high"]
    lines = [
        "# Leakage Report",
        "",
        "This is a heuristic screening report. It does not prove the absence of leakage.",
        f"Leakage policy: `{leakage_policy}`.",
        "",
    ]
    if not risks:
        lines.extend(["No obvious leakage signals were found.", ""])
        return "\n".join(lines)

    if high_risks:
        if leakage_policy == "fail":
            lines.append("High leakage candidates detected. The workflow must stop before model training.")
        else:
            lines.append(
                "High leakage candidates detected. The workflow continues because leakage_policy is `warn`, "
                "but metrics should not be trusted until these columns are reviewed."
            )
        lines.append("")

    lines.extend(["| Severity | Column | Reason |", "|---|---|---|"])
    for risk in risks:
        lines.append(f"| {risk['severity']} | `{risk['column']}` | {risk['reason']} |")
    lines.append("")
    return "\n".join(lines)


def render_model_card(
    task: dict[str, Any],
    bundle: dict[str, Any],
    metrics: dict[str, Any],
    feature_importance: pd.DataFrame,
) -> str:
    top_features = feature_importance.head(10)
    task_section = task.get("task", {})
    run_section = task.get("run", {})
    lines = [
        "# Model Card",
        "",
        "## Intended Use",
        "",
        "This model is a local baseline for reproducible tabular machine learning experiments driven by an agent workflow.",
        "It is not production-ready and should not be used for automated decisions without domain review.",
        "",
        "## Training Setup",
        "",
        f"- Task type: `{task_section.get('type', 'binary_classification')}`",
        f"- Selected model: `{bundle['selected_model_name']}`",
        f"- Selection metric: `{bundle['selection_metric']}`",
        f"- Random seed: `{run_section.get('random_seed', 42)}`",
        "",
        "## Holdout Metrics",
        "",
    ]
    for key, value in metrics.items():
        rendered = "null" if value is None else f"{value:.4f}"
        lines.append(f"- {key}: {rendered}")

    lines.extend(["", "## Top Features", ""])
    if top_features.empty:
        lines.append("Feature importance is not available for the selected model.")
    else:
        feature_rows = []
        for row in top_features.itertuples(index=False):
            feature_rows.append([f"`{row.feature}`", f"{row.importance:.6f}", row.importance_type])
        lines.append(markdown_table(["Feature", "Importance", "Type"], feature_rows, ["left", "right", "left"]))

    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- Supports CSV binary classification only.",
            "- Uses simple train/test validation, not nested cross-validation.",
            "- Leakage checks are heuristic and require human review.",
            "- Metrics may be unstable for small or non-representative datasets.",
            "",
        ]
    )
    return "\n".join(lines)


def render_final_report(
    profile: dict[str, Any],
    leakage_risks: list[dict[str, Any]],
    comparison: pd.DataFrame,
    metrics: dict[str, Any],
    feature_importance: pd.DataFrame,
    bundle: dict[str, Any],
    leakage_policy: str = "warn",
) -> str:
    high_risks = [risk for risk in leakage_risks if risk["severity"] == "high"]
    lines = [
        "# Final Report",
        "",
        "## Dataset Summary",
        "",
        f"- Rows analyzed: {profile['rows']}",
        f"- Columns analyzed: {profile['columns']}",
        f"- Target: `{profile['target']}`",
        f"- Feature columns used: {len(profile['feature_columns'])}",
        "",
        "## Class Balance",
        "",
        *_render_class_balance_lines(profile["class_balance"]),
        "",
        "## Model Results",
        "",
        f"- Selected model: `{bundle['selected_model_name']}`",
        f"- Selection metric: `{bundle['selection_metric']}`",
        "- average_precision is reported as PR-AUC when probability scores are available.",
        "",
        "### Model Comparison",
        "",
        dataframe_to_markdown(comparison),
        "",
        "### Final Holdout Metrics",
        "",
    ]
    for key, value in metrics.items():
        rendered = "null" if value is None else f"{value:.4f}"
        lines.append(f"- {key}: {rendered}")

    lines.extend(
        [
            "",
            "### Threshold Analysis",
            "",
            "See `threshold_report.csv` for precision, recall, f1, and predicted positive rate across thresholds.",
            "The default threshold 0.5 may not be suitable for imbalanced or risk-like tasks.",
        ]
    )

    lines.extend(["", "## Leakage Review", ""])
    lines.append(f"- Leakage policy: `{leakage_policy}`")
    if leakage_risks:
        if high_risks:
            lines.append(
                "- High leakage warning: high severity candidates were detected; metrics should not be trusted "
                "until these predictors are reviewed or removed."
            )
        for risk in leakage_risks:
            lines.append(f"- {risk['severity']}: `{risk['column']}` - {risk['reason']}")
    else:
        lines.append("- No obvious leakage signals were found by the heuristic checks.")

    lines.extend(["", "## Top Features", ""])
    if feature_importance.empty:
        lines.append("Feature importance is not available for the selected model.")
    else:
        feature_rows = []
        for row in feature_importance.head(10).itertuples(index=False):
            feature_rows.append([f"`{row.feature}`", f"{row.importance:.6f}", row.importance_type])
        lines.append(markdown_table(["Feature", "Importance", "Type"], feature_rows, ["left", "right", "left"]))

    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- This is a reproducible local baseline workflow, not a production AutoML system.",
            "- Only CSV binary classification is supported.",
            "- The split is a single seeded holdout; results can vary with dataset size and class balance.",
            "- Accuracy may be misleading for imbalanced targets; review recall, precision, average_precision, and threshold trade-offs.",
            "- Feature importance is model-specific and should be interpreted cautiously.",
            "- No deployment, monitoring, fairness, privacy, or business impact validation is included.",
            "",
            "## Recommended Next Steps",
            "",
            "- Review leakage warnings and remove invalid predictors before trusting metrics.",
            "- Add domain-specific validation and stronger train/validation/test or cross-validation protocols.",
            "- Compare against business-relevant thresholds, costs, and calibration requirements.",
            "- Inspect errors by segment before considering any production workflow.",
            "",
        ]
    )
    return "\n".join(lines)
