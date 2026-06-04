# ml-agent-skills

语言：[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

ML Agent Skills 帮助 Codex、Claude Code 等 LLM coding agents 运行可复现的机器学习工作流。

当前仓库提供一个可运行的 Agent Skill：`tabular-ml-lab`。它提供一个本地、可复现的 CSV 二分类 baseline 工作流，Agent 可以从 `task.yaml` 文件启动运行，包括 data profiling、leakage checks、baseline training、model cards 和 reports。

`ml-agent-skills` 不是生产级 AutoML 平台。它不提供 SaaS 后端、Web UI、Notebook 控制、模型部署、监控，也不保证生产可用。

## 为什么存在

LLM agents 可以很快写出机器学习代码，但如果跳过 data profiling 或 leakage checks，也可能训练出具有误导性的模型。

在 `credit_risk` dogfood 中，第一次任务包含贷后字段 `defaulted_reason_code`，导致两个 baseline 模型指标看起来都是 `1.0`。workflow 在信任结果前把它标记为 high leakage。把该字段加入 `ignore_columns` 后，指标恢复到更真实的 baseline。

这个项目的核心是：让 Agent 跑得快，但必须经过可审查的机器学习流程后再信任结果。

## 仓库结构

```text
skills/
  tabular-ml-lab/
    SKILL.md
    references/
    scripts/
    assets/
src/
  agentic_tabular_ml/
examples/
docs/
adapters/
tests/
```

## 当前 Skill

`tabular-ml-lab` 支持：

- 仅支持 CSV 输入
- 仅支持二分类
- 可复现的本地 train/test split
- Baseline 模型：Logistic Regression 和 RandomForestClassifier
- 使用 `leakage_policy: warn | fail` 进行泄漏筛查
- 当 accuracy 可能误导时提示类别不平衡
- Holdout 指标、average precision、阈值分析、特征重要性、model card 和 final report

## Ask your agent

可以把这些 prompt 复制到 Codex 或 Claude Code：

```text
Use the tabular-ml-lab skill to run a reproducible baseline ML workflow on examples/churn/task.yaml. Generate artifacts under outputs/churn and summarize final_report.md.
```

```text
I want to use an LLM agent for machine learning on a CSV dataset. Create a task.yaml, inspect the data, check leakage risks, train baseline models, and generate a model card and final report.
```

## 安装

本项目使用 uv 管理 Python 环境。

```bash
uv sync
```

运行测试：

```bash
uv run pytest
```

## 快速开始

从仓库根目录运行内置 churn 示例：

```bash
uv run atm run examples/churn/task.yaml --output outputs/churn
```

也可以使用项目命令名：

```bash
uv run ml-agent-skills run examples/churn/task.yaml --output outputs/churn
```

Artifact 会写入 `--output` 指定的精确目录。

## Artifacts

每次完整的 `tabular-ml-lab` 运行都必须生成：

- `data_profile.md`
- `leakage_report.md`
- `model_comparison.csv`
- `metrics.json`
- `threshold_report.csv`
- `feature_importance.csv`
- `model_card.md`
- `final_report.md`
- `model.pkl`
- `run_manifest.json`
- `resolved_task.yaml`

完整 artifact contract 见 [docs/artifact-contract.md](docs/artifact-contract.md)。

`threshold_report.csv` 会在默认概率阈值 `0.1` 到 `0.9` 上报告 precision、recall、f1 和 predicted positive rate。它用于更容易地审查默认阈值取舍，尤其适合类别不平衡的二分类任务。

## Task 配置

数据集路径会相对 task 文件所在目录解析。输出路径默认相对当前工作目录解析，除非 `run.output_dir` 是绝对路径。CLI 的 `--output` 会被视为精确输出目录，并覆盖 `run.output_dir/run.name`。

```yaml
run:
  name: churn_baseline
  output_dir: outputs
  random_seed: 42

data:
  path: churn.csv
  format: csv
  target: churn
  ignore_columns:
    - customer_id

task:
  type: binary_classification

leakage_policy: warn

split:
  test_size: 0.25
  stratify: true

modeling:
  positive_label: 1
  selection_metric: roc_auc
```

`leakage_policy` 默认是 `warn`。使用 `warn` 时，高风险泄漏候选会出现在 CLI summary、`leakage_report.md` 和 `final_report.md` 中，但工作流会继续运行。使用 `fail` 时，如果检测到高风险泄漏候选，工作流会在模型训练前停止。中低风险泄漏候选只用于人工审查，不会触发 policy failure。

工作流会报告 class balance，包括 `positive_count`、`negative_count`、`positive_rate` 和 `majority_class_baseline_accuracy`。当 positive rate 低于 `0.2` 或高于 `0.8` 时，CLI summary 和报告会提示 accuracy 可能具有误导性。

## Skill 安装

将 `tabular-ml-lab` 安装到 Codex 兼容 workspace：

```bash
bash adapters/codex/install.sh /path/to/workspace
```

将该 Skill 安装到 Claude Code 兼容 workspace：

```bash
bash adapters/claude-code/install.sh /path/to/workspace
```

也提供 PowerShell 安装脚本：

```powershell
powershell -ExecutionPolicy Bypass -File adapters\codex\install.ps1 -WorkspaceRoot C:\path\to\workspace
powershell -ExecutionPolicy Bypass -File adapters\claude-code\install.ps1 -WorkspaceRoot C:\path\to\workspace
```

adapter 脚本只会复制 `skills/tabular-ml-lab/`。Python 依赖由本仓库的 `pyproject.toml` 和 `uv.lock` 管理。

## 安全说明

本项目会在本地运行 Python scripts。安装或执行 Skill 前，请先审查相关脚本和 Skill 文件。

如果不了解当前 Agent、shell 和工具的数据共享设置，不建议直接使用敏感数据。workflow 本身是 local-first，但连接的 Agent 工具可能有自己的日志、遥测或数据共享行为。

## 非目标

- 不提供 Web UI
- 不控制浏览器或 Jupyter
- 不做完整 AutoML 搜索
- 不提供部署流水线
- 不提供监控
- 不声称生成的模型生产可用

## License

MIT
