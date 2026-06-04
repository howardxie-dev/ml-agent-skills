# Skill Routing Prompts

These prompts are for manual routing checks. They do not run an automated model evaluation yet.

## Should Trigger `tabular-ml-lab`

| Prompt | Expected behavior |
| --- | --- |
| How can I use Codex to train a baseline model on my CSV? | Use `tabular-ml-lab`; ask for or create a `task.yaml`, then run the CSV binary classification workflow. |
| Use an LLM agent to inspect this dataset and check leakage. | Use `tabular-ml-lab` when the dataset is tabular CSV and the task is binary classification; run profiling and leakage checks before training. |
| Can Claude Code create a model card for my binary classifier? | Use `tabular-ml-lab` if the model card should come from the local tabular baseline workflow artifacts. |
| Run a reproducible machine learning workflow on `examples/churn/task.yaml`. | Use `tabular-ml-lab`; run the full workflow and summarize generated artifacts. |
| I have a CSV with a binary target and want Logistic Regression and RandomForest baselines. | Use `tabular-ml-lab`; train the supported baseline classifiers. |
| Check whether my tabular model has leakage and produce a final report. | Use `tabular-ml-lab`; inspect leakage risks and generate reports from artifacts. |
| Use Codex to profile CSV data, train baselines, and generate a model card. | Use `tabular-ml-lab`; follow the fixed workflow. |
| I want average precision, ROC-AUC, and a threshold report for a binary classifier. | Use `tabular-ml-lab` if the task is CSV binary classification. |
| Please run `examples/credit_risk/task.yaml` and explain class imbalance warnings. | Use `tabular-ml-lab`; run the example and summarize final report warnings. |
| Create a task.yaml for my CSV churn dataset and run baseline training with leakage checks. | Use `tabular-ml-lab`; create the task config, run profiling, leakage checks, training, evaluation, and reporting. |

## Should Not Trigger `tabular-ml-lab`

| Prompt | Expected behavior |
| --- | --- |
| Train an image classification model on photos of defects. | Do not use `tabular-ml-lab`; it supports CSV binary classification, not images. |
| Fine-tune an LLM on my customer support transcripts. | Do not use `tabular-ml-lab`; it does not fine-tune LLMs. |
| Forecast next month's revenue with a time series model. | Do not use `tabular-ml-lab`; time series forecasting is out of scope. |
| Deploy this model to a production API. | Do not use `tabular-ml-lab`; deployment is a non-goal. |
| Set up real-time model monitoring and drift alerts. | Do not use `tabular-ml-lab`; monitoring is a non-goal. |
| Build a Web UI for experimenting with models. | Do not use `tabular-ml-lab`; Web UI work is out of scope. |
| Run hyperparameter search across XGBoost, LightGBM, and neural nets. | Do not use `tabular-ml-lab`; full AutoML search and extra backends are out of scope. |
| Cluster my unlabeled dataset into customer segments. | Do not use `tabular-ml-lab`; it supports binary classification only. |
| Summarize this PDF research paper about machine learning. | Do not use `tabular-ml-lab`; no CSV workflow is being requested. |
| Create a Jupyter notebook for exploratory analysis. | Do not use `tabular-ml-lab`; notebook workflows are a non-goal. |
