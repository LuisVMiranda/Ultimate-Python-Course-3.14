# Feature Tables, Splits, And Reproducible Exports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a feature table from selected pandas columns.
- Separate identifiers, features, and labels.
- Create a deterministic train/validation split.
- Fit simple cleaning values on training rows only.
- Export cleaned data and metadata reproducibly.

## 🧠 Layman Explanation

A feature table is the table you are willing to hand to a model. It should not contain everything from the raw file. It should contain carefully selected inputs, a label when training needs one, and enough metadata for another person to understand how it was made.

> Key mental model: raw data is what arrived; a feature table is what you can defend.

Before export, split the data. Any learned cleaning value, such as a median fill value, should be learned from training rows only.

## 🌍 Why This Matters

In real work, datasets are reused across experiments. If the export does not say which columns are features, which column is the label, how rows were split, or how missing values were handled, the next model experiment becomes guesswork. Reproducible exports protect teamwork, reviews, and portfolio credibility.

## 📚 Concept Walkthrough

| Piece | Meaning | Professional Rule |
|---|---|---|
| Identifier | Row tracking value | Keep for audit, not as a model input |
| Feature | Input available at prediction time | Review for privacy and leakage |
| Label | Value the model learns to predict | Never invent missing labels |
| Split | Train/validation separation | Decide before fitting learned transforms |
| Metadata | How the export was made | Save beside exported files |

## 💻 Code Example

```python
import json
from pathlib import Path

import pandas as pd


FEATURE_COLUMNS = ["category", "message_words", "account_age_days"]
LABEL_COLUMN = "was_escalated"
ID_COLUMN = "ticket_id"


def split_by_ticket_id(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = frame.sort_values(ID_COLUMN).reset_index(drop=True)
    validation_mask = ordered.index % 3 == 0
    validation = ordered[validation_mask].copy()
    training = ordered[~validation_mask].copy()
    return training, validation


def fit_training_medians(training: pd.DataFrame, numeric_columns: list[str]) -> dict[str, float]:
    return {column: float(training[column].median()) for column in numeric_columns}


def apply_medians(frame: pd.DataFrame, medians: dict[str, float]) -> pd.DataFrame:
    cleaned = frame.copy()
    for column, value in medians.items():
        cleaned[column] = cleaned[column].fillna(value)
    return cleaned


def export_dataset_package(
    training: pd.DataFrame,
    validation: pd.DataFrame,
    metadata_path: Path,
) -> None:
    metadata = {
        "feature_columns": FEATURE_COLUMNS,
        "label_column": LABEL_COLUMN,
        "id_column": ID_COLUMN,
        "training_rows": int(len(training)),
        "validation_rows": int(len(validation)),
        "split_rule": "Sort by ticket_id; every third row is validation.",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


raw = pd.DataFrame(
    {
        "ticket_id": ["T-1003", "T-1001", "T-1002", "T-1004", "T-1005"],
        "category": ["billing", "billing", "technical", "account", "technical"],
        "message_words": [35, 84, None, 120, 240],
        "account_age_days": [460, 120, 14, 90, 30],
        "was_escalated": [False, False, True, True, False],
    }
)

training_raw, validation_raw = split_by_ticket_id(raw)
medians = fit_training_medians(training_raw, ["message_words", "account_age_days"])
training_clean = apply_medians(training_raw, medians)
validation_clean = apply_medians(validation_raw, medians)

feature_training = training_clean[[ID_COLUMN, *FEATURE_COLUMNS, LABEL_COLUMN]]
feature_validation = validation_clean[[ID_COLUMN, *FEATURE_COLUMNS, LABEL_COLUMN]]

export_dataset_package(feature_training, feature_validation, Path("dataset_metadata.json"))

print(feature_training)
print(feature_validation)
```

The code learns medians from training rows only, applies those values to validation rows, and writes metadata. In a real project, you would also export CSV files and review them.

## 📦 Export Checklist

| Export Item | Why It Matters | Example |
|---|---|---|
| Training CSV | Model fitting input | `train.csv` |
| Validation CSV | Honest evaluation input | `validation.csv` |
| Metadata JSON | Reproducibility | `dataset_metadata.json` |
| Feature list | Column meaning | `category`, `message_words` |
| Split rule | Evaluation trust | Date-based or deterministic rule |
| Cleaning values | Repeatability | Training medians |

## ⚠️ Common Mistakes

- Splitting after fitting median or scaling values.
- Exporting every raw column, including identifiers and private text.
- Forgetting to save the split rule.
- Using random splits without storing a seed or rule.
- Treating validation data as another training cleanup source.

## 💡 Reminder

The validation set is a guest at cleaning time. It receives training decisions; it does not help make them.

## 🧼 Clean-Code Lens

- Define feature, label, and ID columns as constants.
- Make split logic deterministic and documented.
- Fit learned cleaning values on training rows only.
- Save metadata in a machine-readable format such as JSON.
- Keep file export paths explicit and reviewable.

## 🧪 Practice Tasks

1. Add `channel` to `FEATURE_COLUMNS` after documenting why it is safe.
2. Add `medians` to the metadata export.
3. Export `feature_training` and `feature_validation` to CSV files.
4. Explain why a date-based split may be better than a random split for future-facing prediction.
5. Add a check that label values are not missing before export.

## ✅ Knowledge Check

1. What is the difference between raw data and a feature table?
2. Why should identifiers usually stay out of model features?
3. Why must learned cleaning values be fit on training rows only?
4. What metadata should accompany exported datasets?
5. How does a deterministic split help reproducibility?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: available before prediction, no private identity, category normalization
END

TASK 2
BEGIN
  CONSIDER: metadata dictionary, medians, JSON serializable floats
END

TASK 3
BEGIN
  CONSIDER: to_csv, index=False, train and validation paths
END

TASK 4
BEGIN
  CONSIDER: future data, deployment behavior, time leakage
END

TASK 5
BEGIN
  CONSIDER: LABEL_COLUMN, isna, reject missing labels
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas `DataFrame.to_csv` API reference](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html)
- [pandas IO tools](https://pandas.pydata.org/docs/user_guide/io.html)
- [Google Machine Learning Crash Course: Data splits](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets)

## 🧭 Takeaways

- A feature table is a defended, documented subset of raw data.
- Splits must happen before learned cleaning decisions.
- Metadata is part of the dataset, not an optional note.
- Reproducible exports make later modeling work trustworthy.

