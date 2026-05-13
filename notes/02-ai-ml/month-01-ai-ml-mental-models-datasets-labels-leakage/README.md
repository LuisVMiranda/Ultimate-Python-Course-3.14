# Month 01: AI/ML Mental Models, Datasets, Labels, And Leakage

## 🎯 Month Goal

By the end of this month, learners can explain what AI and machine learning systems actually do, inspect a small dataset with Python, document features and labels, identify privacy and bias risks, avoid basic data leakage, and produce a dataset quality report before training any model.

## Required Prior Knowledge

- Core Python functions, dictionaries, lists, files, exceptions, and `dataclasses`.
- Basic CSV and JSON handling.
- Basic testing and debugging habits.
- Comfort reading simple tables and percentages.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | AI/ML mental models and problem framing | Explain prediction, classification, regression, and automation boundaries. |
| 2 | Datasets, features, labels, and targets | Inspect rows, columns, missing values, and target definitions. |
| 3 | Data collection, privacy, documentation, and label quality | Create a small data card and identify risky assumptions. |
| 4 | Leakage, splits, baselines, and capstone report | Produce a dataset quality report with safe next-step recommendations. |

## 📚 Lessons

1. `01-what-ai-and-ml-actually-are.md`
2. `02-datasets-features-labels-and-targets.md`
3. `03-data-collection-privacy-and-documentation.md`
4. `04-label-quality-bias-and-ground-truth.md`
5. `05-data-leakage-splits-and-baseline-thinking.md`
6. `06-dataset-quality-report-capstone.md`

## 🧪 Capstone

Build a **dataset quality report** for a small support-ticket dataset. The report should:

- Describe the prediction goal.
- Count rows, features, labels, and missing values.
- Flag privacy-sensitive columns.
- Check class balance.
- Identify leakage-prone columns.
- Recommend whether the dataset is ready for modeling.
- Save the report as readable JSON.

## 🧼 Quality Gates

- Learner can explain AI, ML, model, dataset, feature, label, target, leakage, baseline, and validation split in plain language.
- Learner can inspect a CSV file with `csv.DictReader` instead of guessing from a few rows.
- Learner can separate data inspection from reporting.
- Learner can explain why privacy and label quality matter before model training.
- Learner can reject a modeling idea when the available data cannot support it.
- Learner can produce portfolio evidence that is honest about limitations.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Google Machine Learning Crash Course: Framing](https://developers.google.com/machine-learning/crash-course/framing/ml-terminology)

