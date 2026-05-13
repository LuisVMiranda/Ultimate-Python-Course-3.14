# Cleaning Pipelines, Quality Checks, And Exports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Organize cleaning steps into a repeatable pipeline.
- Add quality checks after cleaning.
- Export clean data and a cleaning report separately.
- Avoid leaking private fields in public outputs.
- Write small tests for cleaning behavior.

## 🧠 Layman Explanation

A cleaning pipeline is a checklist that runs the same way every time. Instead of clicking around or changing cells by memory, you create functions: load, standardize, clean, check, export. This makes your analysis easier to repeat and easier for another person to review.

> Key mental model: a cleaning pipeline turns judgment into a repeatable process.

## 🌍 Why This Matters

In a job, the same report often runs weekly or monthly. If cleaning rules live only in a notebook author's memory, the report is fragile. A pipeline makes the work testable and helps future analysts understand what changed from raw input to clean output.

## 📚 Concept Walkthrough

| Pipeline Step | Responsibility | Failure It Prevents |
|---|---|---|
| Load | Read raw data with expected types | Hidden parser surprises |
| Standardize | Rename and normalize fields | Inconsistent table shape |
| Clean | Apply missing and outlier rules | Unclear analysis decisions |
| Check | Validate output contract | Quiet broken exports |
| Export | Save clean data and report | Mixing private raw data with public results |

## 💻 Code Example

```python
from io import StringIO
from typing import Any

import pandas as pd


SURVEY = """response_id,submitted_at,email,age,satisfaction,department
R001,2026-04-01,a@example.com,29,5,Support
R002,2026-04-01,b@example.com,,4,support
R003,2026-04-02,c@example.com,150,2,Billing
"""


PUBLIC_COLUMNS = ["response_id", "submitted_at", "age", "age_was_missing", "satisfaction", "department", "age_flag"]


def clean_survey(csv_text: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    raw = pd.read_csv(StringIO(csv_text), dtype=str).replace("", pd.NA)
    prepared = raw.assign(
        submitted_at=pd.to_datetime(raw["submitted_at"], format="%Y-%m-%d", errors="raise"),
        age=pd.to_numeric(raw["age"], errors="coerce"),
        satisfaction=pd.to_numeric(raw["satisfaction"], errors="raise"),
        department=raw["department"].str.strip().str.title(),
    )

    age_median = prepared.loc[prepared["age"].between(13, 110), "age"].median()
    cleaned = prepared.assign(
        age_was_missing=prepared["age"].isna(),
        age_flag=prepared["age"].where(prepared["age"].between(13, 110)).isna(),
        age=prepared["age"].where(prepared["age"].between(13, 110)).fillna(age_median),
    )

    public = cleaned.loc[:, PUBLIC_COLUMNS].copy()
    report = {
        "raw_rows": int(len(raw)),
        "clean_rows": int(len(public)),
        "age_fill_value": float(age_median),
        "age_flag_count": int(public["age_flag"].sum()),
        "private_columns_excluded": ["email"],
    }
    return public, report


def validate_clean_survey(cleaned: pd.DataFrame) -> None:
    missing_public_columns = set(PUBLIC_COLUMNS).difference(cleaned.columns)
    if missing_public_columns:
        raise ValueError(f"Clean export missing columns: {sorted(missing_public_columns)}")

    if cleaned["response_id"].duplicated().any():
        raise ValueError("Clean export contains duplicate response IDs")

    if not cleaned["satisfaction"].between(1, 5).all():
        raise ValueError("Clean export contains invalid satisfaction scores")

    if "email" in cleaned.columns:
        raise ValueError("Clean export must not include private email field")


cleaned, report = clean_survey(SURVEY)
validate_clean_survey(cleaned)
print(cleaned)
print(report)
```

The report is not decoration. It is part of the deliverable because it explains what the clean file contains and what it does not contain.

## 🧪 Focused Test Example

```python
def test_cleaning_removes_private_columns() -> None:
    cleaned, report = clean_survey(SURVEY)

    assert "email" not in cleaned.columns
    assert report["private_columns_excluded"] == ["email"]
    validate_clean_survey(cleaned)


test_cleaning_removes_private_columns()
```

Small tests like this protect the cleaning contract when you later add columns or change rules.

## ⚠️ Common Mistakes

- Exporting a clean CSV without the cleaning report.
- Letting private columns pass through because they were not used in charts.
- Writing cleaning code that depends on notebook cell order.
- Validating raw data but forgetting to validate the final export.
- Changing a cleaning threshold without updating the report.

## 💡 Reminder

Clean data and cleaning reports should travel together. The table shows the result; the report explains the decisions.

## 🧼 Clean-Code Lens

- Keep a `PUBLIC_COLUMNS` list for export boundaries.
- Validate final output, not only input.
- Return reports as plain dictionaries that can be serialized.
- Keep pipeline functions deterministic.
- Make privacy checks part of the quality gate.

## 🧪 Practice Tasks

1. Add duplicate-response validation to `clean_survey`.
2. Add a `cleaning_version` field to the report.
3. Export `cleaned` to `clean-survey.csv` with `index=False`.
4. Export `report` as `cleaning-report.json`.
5. Add a test that fails if `comment` appears in public output.

## ✅ Knowledge Check

1. Why is a cleaning pipeline better than manual notebook edits?
2. What does `PUBLIC_COLUMNS` protect?
3. Why should the final clean export be validated?
4. What should travel with a clean dataset?
5. Why are small cleaning tests useful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: response_id, duplicated, ValueError
END

TASK 2
BEGIN
  CONSIDER: report dictionary, semantic date or version label
END

TASK 3
BEGIN
  CONSIDER: to_csv, index false, output path
END

TASK 4
BEGIN
  CONSIDER: json module, write_text, report dictionary
END

TASK 5
BEGIN
  CONSIDER: public columns, assert not in cleaned.columns
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas API reference: `DataFrame.to_csv`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html)
- [pandas API reference: `DataFrame.assign`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html)

## 🧭 Takeaways

- A cleaning pipeline makes analysis repeatable.
- Quality checks should run after cleaning.
- Public exports need explicit privacy boundaries.
- Tests protect cleaning rules from accidental drift.
