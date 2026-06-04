# ml-agent-skills

言語：[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

ローカル ML エージェントワークフロー向けのマルチ Skill リポジトリです。

このリポジトリには現在、実行可能な Skill として `tabular-ml-lab` が含まれています。これは `task.yaml` から実行できる、ローカルで再現可能な CSV 二値分類 baseline ワークフローです。

`ml-agent-skills` は本番向け AutoML プラットフォームではありません。SaaS バックエンド、Web UI、Notebook 操作、モデルデプロイ、監視、本番利用の保証は提供しません。

## リポジトリ構成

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

## 現在の Skill

`tabular-ml-lab` は次をサポートします。

- CSV 入力のみ
- 二値分類のみ
- seed 固定のローカル train/test split
- Baseline モデル：Logistic Regression と RandomForestClassifier
- `leakage_policy: warn | fail` によるリーク検査
- accuracy が誤解を招く可能性がある場合のクラス不均衡警告
- Holdout 指標、average precision、しきい値分析、特徴量重要度、model card、final report

## インストール

このプロジェクトは Python 環境管理に uv を使用します。

```bash
uv sync
```

テストを実行します。

```bash
uv run pytest
```

## クイックスタート

リポジトリルートから同梱の churn サンプルを実行します。

```bash
uv run atm run examples/churn/task.yaml --output outputs/churn
```

プロジェクトコマンド名も使用できます。

```bash
uv run ml-agent-skills run examples/churn/task.yaml --output outputs/churn
```

Artifacts は `--output` に渡した正確な出力ディレクトリに書き込まれます。

## Artifacts

`tabular-ml-lab` の完全な実行では、次のファイルを生成する必要があります。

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

完全な artifact contract は [docs/artifact-contract.md](docs/artifact-contract.md) を参照してください。

`threshold_report.csv` は、デフォルトの確率しきい値 `0.1` から `0.9` に対して precision、recall、f1、predicted positive rate を報告します。これは、とくにクラス不均衡のある二値分類タスクで、デフォルトしきい値のトレードオフを確認しやすくするためのものです。

## Task 設定

データセットパスは task ファイルの場所を基準に解決されます。出力パスは `run.output_dir` が絶対パスでない限り、現在の作業ディレクトリを基準に解決されます。CLI の `--output` は正確な出力ディレクトリとして扱われ、`run.output_dir/run.name` を上書きします。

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

`leakage_policy` のデフォルトは `warn` です。`warn` では、高 severity のリーク候補が CLI summary、`leakage_report.md`、`final_report.md` に表示されますが、ワークフローは継続します。`fail` では、高 severity のリーク候補が検出された場合、モデル学習前にワークフローを停止します。medium と low severity のリーク候補はレビュー対象として報告されますが、policy failure は発生しません。

ワークフローは `positive_count`、`negative_count`、`positive_rate`、`majority_class_baseline_accuracy` を使って class balance を報告します。positive rate が `0.2` 未満または `0.8` 超の場合、CLI summary とレポートは accuracy が誤解を招く可能性があることを警告します。

## Skill のインストール

`tabular-ml-lab` Skill を Codex 互換 workspace にインストールします。

```bash
bash adapters/codex/install.sh /path/to/workspace
```

Claude Code 互換 workspace にインストールします。

```bash
bash adapters/claude-code/install.sh /path/to/workspace
```

PowerShell 用インストーラーもあります。

```powershell
powershell -ExecutionPolicy Bypass -File adapters\codex\install.ps1 -WorkspaceRoot C:\path\to\workspace
powershell -ExecutionPolicy Bypass -File adapters\claude-code\install.ps1 -WorkspaceRoot C:\path\to\workspace
```

adapter スクリプトは `skills/tabular-ml-lab/` のみをコピーします。Python 依存関係はこのリポジトリの `pyproject.toml` と `uv.lock` で管理されます。

## 非目標

- Web UI は提供しません
- ブラウザや Jupyter の操作は行いません
- 完全な AutoML search は行いません
- デプロイパイプラインは提供しません
- 監視は提供しません
- 生成されたモデルが本番利用可能であるとは主張しません

## License

MIT
