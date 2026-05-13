# Clean Training Dataset Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small pandas cleaning pipeline for ML preparation.
- Validate raw CSV columns and row counts.
- Normalize categories, handle missing values, and preserve labels safely.
- Join a trusted lookup table without row duplication.
- Export train/validation datasets with metadata and risk notes.

## 🧠 Layman Explanation

This capstone asks you to behave like the person responsible for handing clean data to a modeling teammate. Your job is not to make the data look perfect. Your job is to make it honest, consistent, documented, and safe enough for a first model experiment.

> Key mental model: a clean training dataset is a reviewed contract, not just a cleaned file.

You will create the dataset package that Month 04 can use when scikit-learn enters the course.

## 🌍 Why This Matters

Many beginner ML projects jump from CSV to model training in one notebook cell. Professional teams cannot work that way. They need repeatable data preparation, reviewed assumptions, leakage controls, privacy boundaries, and artifacts that can be regenerated.

This capstone gives you portfolio evidence: not just "I trained a model," but "I prepared trustworthy model input."

## 📚 Concept Walkthrough

| Project Piece | Requirement | Professional Reason |
|---|---|---|
| Raw input | Ticket CSV with labels | Represents a business export |
| Contract checks | Required columns and non-empty rows | Catches broken files early |
| Cleaning | Categories, numeric values, missing values | Makes data consistent |
| Lookup join | Region names from stable table | Practices safe enrichment |
| Split | Deterministic train/validation sets | Protects evaluation honesty |
| Metadata | JSON report | Makes decisions reproducible |

## 💻 Code Example

```python
import json
from io import StringIO
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "ticket_id",
    "category",
    "region_code",
    "message_words",
    "account_age_days",
    "was_escalated",
}
FEATURE_COLUMNS = ["category", "region_name", "message_words", "account_age_days"]
LABEL_COLUMN = "was_escalated"
ID_COLUMN = "ticket_id"


def load_raw_ticket_data(csv_text: str) -> pd.DataFrame:
    frame = pd.read_csv(StringIO(csv_text))
    if frame.empty:
        raise ValueError("ticket dataset is empty")
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {', '.join(sorted(missing))}")
    return frame


def normalize_categories(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    for column in ["category", "region_code"]:
        normalized = cleaned[column].astype("string").str.strip().str.upper()
        cleaned[column] = normalized.replace("", pd.NA).fillna("UNKNOWN")
    return cleaned


def attach_regions(tickets: pd.DataFrame) -> pd.DataFrame:
    regions = pd.DataFrame(
        {
            "region_code": ["NA", "EU", "LATAM", "UNKNOWN"],
            "region_name": ["North America", "Europe", "Latin America", "Unknown"],
        }
    )
    if regions["region_code"].duplicated().any():
        raise ValueError("region lookup contains duplicate keys")
    joined = tickets.merge(regions, on="region_code", how="left", validate="many_to_one")
    if len(joined) != len(tickets):
        raise ValueError("region join changed row count")
    joined["region_name"] = joined["region_name"].fillna("Unknown")
    return joined


def split_dataset(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ordered = frame.sort_values(ID_COLUMN).reset_index(drop=True)
    validation_mask = ordered.index % 4 == 0
    return ordered[~validation_mask].copy(), ordered[validation_mask].copy()


def clean_numeric_values(
    training: pd.DataFrame,
    validation: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, float]]:
    numeric_columns = ["message_words", "account_age_days"]
    training_clean = training.copy()
    validation_clean = validation.copy()

    for column in numeric_columns:
        training_clean[column] = pd.to_numeric(training_clean[column], errors="coerce")
        validation_clean[column] = pd.to_numeric(validation_clean[column], errors="coerce")

    if training_clean[LABEL_COLUMN].isna().any() or validation_clean[LABEL_COLUMN].isna().any():
        raise ValueError("labeled dataset contains missing labels")

    medians = {column: float(training_clean[column].median()) for column in numeric_columns}
    for column, median in medians.items():
        training_clean[column] = training_clean[column].fillna(median)
        validation_clean[column] = validation_clean[column].fillna(median)

    return training_clean, validation_clean, medians


def build_dataset_package(csv_text: str, output_dir: Path) -> dict[str, object]:
    raw = load_raw_ticket_data(csv_text)
    normalized = normalize_categories(raw)
    enriched = attach_regions(normalized)
    training_raw, validation_raw = split_dataset(enriched)
    training_clean, validation_clean, medians = clean_numeric_values(training_raw, validation_raw)

    export_columns = [ID_COLUMN, *FEATURE_COLUMNS, LABEL_COLUMN]
    training_export = training_clean[export_columns]
    validation_export = validation_clean[export_columns]

    output_dir.mkdir(parents=True, exist_ok=True)
    training_export.to_csv(output_dir / "train.csv", index=False)
    validation_export.to_csv(output_dir / "validation.csv", index=False)

    metadata: dict[str, object] = {
        "feature_columns": FEATURE_COLUMNS,
        "label_column": LABEL_COLUMN,
        "id_column": ID_COLUMN,
        "training_rows": int(len(training_export)),
        "validation_rows": int(len(validation_export)),
        "numeric_medians_fit_on_training": medians,
        "split_rule": "Sort by ticket_id; every fourth row is validation.",
        "risk_notes": [
            "Ticket IDs are exported for audit but must not be model features.",
            "Numeric medians are fit on training rows only.",
            "Region lookup is static and validated as many-to-one.",
        ],
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


RAW_CSV = """ticket_id,category,region_code,message_words,account_age_days,was_escalated
T-1001,billing,na,84,120,false
T-1002,technical,eu,,14,true
T-1003,billing,na,35,460,false
T-1004,account,latam,120,90,true
T-1005,technical,eu,240,30,false
"""

result = build_dataset_package(RAW_CSV, Path("clean-ticket-dataset"))
print(json.dumps(result, indent=2))
```

This is still a small teaching example, but it follows the professional sequence: load, validate, normalize, join, split, fit cleaning values on training, export, and document.

## 📝 Capstone Report Outline

| Section | What To Include |
|---|---|
| Goal | What prediction task the dataset prepares for |
| Raw input contract | Required columns, label definition, excluded fields |
| Cleaning decisions | Category normalization, missing-value rules, dtype conversions |
| Join review | Lookup source, key uniqueness, row-count check |
| Split policy | Exact train/validation rule and reason |
| Metadata | Feature list, label column, row counts, medians |
| Risks | Privacy, leakage, bias, small sample limitations |

## ⚠️ Common Mistakes

- Calling the output model-ready without preserving metadata.
- Keeping `ticket_id` as a feature because it is convenient.
- Fitting median values before the train/validation split.
- Joining a lookup table without checking duplicate keys.
- Hiding dropped rows or filled values from the final report.

## 💡 Reminder

The best capstone report makes your choices easy to reproduce and easy to challenge.

## 🧼 Clean-Code Lens

- Keep each pipeline step in a small named function.
- Validate early and fail with clear messages.
- Avoid mutating raw inputs in place.
- Save data artifacts and metadata together.
- Keep privacy and leakage notes in the exported report.

## 🧪 Practice Tasks

1. Add a `channel` column and include it only after documenting why it is safe.
2. Add a missing-value count before and after cleaning to `metadata.json`.
3. Add a check that rejects duplicate `ticket_id` values.
4. Write a one-page Markdown capstone report using the outline above.
5. Explain how Month 04 could use `train.csv` and `validation.csv` for a baseline model.

## ✅ Knowledge Check

1. Why does the capstone split before fitting numeric medians?
2. What makes the region join safer than a many-to-many join?
3. Why is `ticket_id` exported but excluded from `FEATURE_COLUMNS`?
4. What should a reviewer learn from `metadata.json`?
5. Which privacy or leakage risks remain after this pipeline?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: available before prediction, category cleanup, no private identity
END

TASK 2
BEGIN
  CONSIDER: isna sums, before dictionary, after dictionary, JSON metadata
END

TASK 3
BEGIN
  CONSIDER: duplicated ticket_id, reject, row identity
END

TASK 4
BEGIN
  CONSIDER: goal, contract, cleaning, join, split, risks, reproducibility
END

TASK 5
BEGIN
  CONSIDER: train features and label, validation evaluation, no retraining on validation
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas IO tools](https://pandas.pydata.org/docs/user_guide/io.html)
- [pandas working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas merge, join, concatenate and compare](https://pandas.pydata.org/docs/user_guide/merging.html)
- [Google Machine Learning Crash Course: Data splits](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets)

## 🧭 Takeaways

- A clean training dataset is a reproducible package, not a loose file.
- pandas cleaning work must protect labels, identifiers, privacy, and split boundaries.
- Joins and missing-value fills are modeling decisions when they affect features.
- Metadata turns a capstone into professional portfolio evidence.

