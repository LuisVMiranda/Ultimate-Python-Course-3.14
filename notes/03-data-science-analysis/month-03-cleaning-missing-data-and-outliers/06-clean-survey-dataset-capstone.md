# Clean Survey Dataset Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine loading, standardization, missing-data rules, outlier flags, and export checks.
- Build a clean survey dataset from a synthetic messy export.
- Produce a cleaning report that explains row counts, missing values, flags, and privacy decisions.
- Add tests for the cleaning contract.
- Describe portfolio evidence without exposing private respondent data.

## 🧠 Layman Explanation

This capstone is the full cleaning workflow. You start with a messy survey export and finish with two deliverables: a clean public dataset and a cleaning report. The clean dataset is useful for analysis. The report tells reviewers what changed and why.

> Key mental model: a professional clean dataset is both a table and a trustworthy explanation of that table.

## 🌍 Why This Matters

Survey data is common in analyst work: customer satisfaction, employee engagement, product feedback, training evaluation, and research screening. It is also risky because it can contain private identifiers and subjective answers. A strong portfolio project shows that you can clean data without erasing uncertainty or leaking private details.

## 📚 Capstone Design

| Component | Responsibility | Professional Signal |
|---|---|---|
| Loader | Read raw survey text | Clear input boundary |
| Standardizer | Rename, parse, and normalize fields | Repeatable table shape |
| Missing handler | Fill or keep missing values with flags | Honest uncertainty |
| Outlier flagger | Mark suspicious values | Review before deletion |
| Validator | Check final export rules | Reliable output contract |
| Report | Explain cleaning decisions | Stakeholder trust |

## 💻 Code Example

```python
from io import StringIO
from typing import Any

import pandas as pd


RAW_SURVEY = """Response ID,Submitted At,Email,Age,Satisfaction,Department,Duration Minutes,Would Recommend,Comment
R001,2026-04-01,a@example.com,29,5,Support,4,true,Fast answer
R002,2026-04-01,b@example.com,,4, customer support,6,true,Helpful
R003,2026-04-02,c@example.com,150,2,Billing,480,false,Too slow
R004,2026-04-03,d@example.com,41,,Support,5,true,
R004,2026-04-03,d@example.com,41,,Support,5,true,
R005,2026-04-04,e@example.com,36,3,BILLING,9,,Billing unclear
"""


COLUMN_MAP = {
    "Response ID": "response_id",
    "Submitted At": "submitted_at",
    "Email": "email",
    "Age": "age",
    "Satisfaction": "satisfaction",
    "Department": "department",
    "Duration Minutes": "duration_minutes",
    "Would Recommend": "would_recommend",
    "Comment": "comment",
}

DEPARTMENT_MAP = {
    "support": "Support",
    "customer support": "Support",
    "billing": "Billing",
}

PUBLIC_COLUMNS = [
    "response_id",
    "submitted_at",
    "age",
    "age_was_missing",
    "age_flag",
    "satisfaction",
    "satisfaction_was_missing",
    "department",
    "duration_minutes",
    "duration_flag",
    "would_recommend",
]


def load_survey(csv_text: str) -> pd.DataFrame:
    raw = pd.read_csv(StringIO(csv_text), dtype=str).replace("", pd.NA)
    missing_source_columns = set(COLUMN_MAP).difference(raw.columns)
    if missing_source_columns:
        raise ValueError(f"Survey export missing columns: {sorted(missing_source_columns)}")
    return raw


def standardize_survey(raw: pd.DataFrame) -> pd.DataFrame:
    renamed = raw.rename(columns=COLUMN_MAP)
    departments = renamed["department"].str.strip().str.lower().map(DEPARTMENT_MAP)
    if departments.isna().any():
        unknown = sorted(renamed.loc[departments.isna(), "department"].dropna().unique())
        raise ValueError(f"Unknown department labels: {unknown}")

    recommend = renamed["would_recommend"].map({"true": True, "false": False})

    return renamed.assign(
        response_id=renamed["response_id"].str.strip(),
        submitted_at=pd.to_datetime(renamed["submitted_at"], format="%Y-%m-%d", errors="raise"),
        age=pd.to_numeric(renamed["age"], errors="coerce"),
        satisfaction=pd.to_numeric(renamed["satisfaction"], errors="coerce"),
        department=departments,
        duration_minutes=pd.to_numeric(renamed["duration_minutes"], errors="raise"),
        would_recommend=recommend,
    )


def clean_survey(csv_text: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    raw = load_survey(csv_text)
    standardized = standardize_survey(raw)
    duplicate_count = int(standardized["response_id"].duplicated().sum())
    deduplicated = standardized.drop_duplicates(subset=["response_id"], keep="first").copy()

    valid_age = deduplicated["age"].between(13, 110)
    age_fill_value = deduplicated.loc[valid_age, "age"].median()

    duration_q1 = deduplicated["duration_minutes"].quantile(0.25)
    duration_q3 = deduplicated["duration_minutes"].quantile(0.75)
    duration_iqr = duration_q3 - duration_q1
    duration_upper_fence = duration_q3 + (1.5 * duration_iqr)

    cleaned = deduplicated.assign(
        age_was_missing=deduplicated["age"].isna(),
        age_flag=~valid_age,
        age=deduplicated["age"].where(valid_age).fillna(age_fill_value),
        satisfaction_was_missing=deduplicated["satisfaction"].isna(),
        duration_flag=deduplicated["duration_minutes"] > duration_upper_fence,
    )

    public = cleaned.loc[:, PUBLIC_COLUMNS].copy()
    validate_clean_export(public)

    report = {
        "raw_rows": int(len(raw)),
        "clean_rows": int(len(public)),
        "duplicate_response_ids_removed": duplicate_count,
        "age_fill_value": float(age_fill_value),
        "age_flag_count": int(public["age_flag"].sum()),
        "satisfaction_missing_count": int(public["satisfaction_was_missing"].sum()),
        "duration_upper_fence": float(duration_upper_fence),
        "duration_flag_count": int(public["duration_flag"].sum()),
        "private_columns_excluded": ["email", "comment"],
        "decisions": [
            "Kept first response when duplicate response IDs appeared.",
            "Filled missing or invalid ages with median valid age and retained flags.",
            "Kept missing satisfaction values visible instead of inventing ratings.",
            "Flagged suspicious durations instead of deleting rows.",
            "Excluded email and raw comment fields from public output.",
        ],
        "limitations": [
            "Synthetic data is for workflow practice, not a real customer conclusion.",
            "Median-filled ages should not be used as exact respondent ages.",
            "Outlier flags require domain review before removal decisions.",
        ],
    }
    return public, report


def validate_clean_export(cleaned: pd.DataFrame) -> None:
    missing_columns = set(PUBLIC_COLUMNS).difference(cleaned.columns)
    if missing_columns:
        raise ValueError(f"Clean export missing public columns: {sorted(missing_columns)}")

    private_columns = {"email", "comment"}.intersection(cleaned.columns)
    if private_columns:
        raise ValueError(f"Clean export contains private columns: {sorted(private_columns)}")

    if cleaned["response_id"].duplicated().any():
        raise ValueError("Clean export contains duplicate response IDs")

    non_missing_scores = cleaned["satisfaction"].dropna()
    if not non_missing_scores.between(1, 5).all():
        raise ValueError("Satisfaction scores must be between 1 and 5")


cleaned_survey, cleaning_report = clean_survey(RAW_SURVEY)
print(cleaned_survey.to_string(index=False))
print(cleaning_report)
```

This capstone keeps missing satisfaction visible because inventing a rating would create false evidence. It fills age only to support demographic grouping, and it keeps flags so the substitute is transparent.

## 🧪 Focused Test Example

```python
import unittest


class CleanSurveyTests(unittest.TestCase):
    def test_clean_export_excludes_private_fields_and_removes_duplicate(self) -> None:
        cleaned, report = clean_survey(RAW_SURVEY)

        self.assertEqual(report["raw_rows"], 6)
        self.assertEqual(report["clean_rows"], 5)
        self.assertNotIn("email", cleaned.columns)
        self.assertNotIn("comment", cleaned.columns)
        self.assertFalse(cleaned["response_id"].duplicated().any())

    def test_flags_invalid_age_and_suspicious_duration(self) -> None:
        cleaned, report = clean_survey(RAW_SURVEY)

        self.assertGreaterEqual(report["age_flag_count"], 1)
        self.assertGreaterEqual(report["duration_flag_count"], 1)
        self.assertTrue(cleaned["age_flag"].any())
        self.assertTrue(cleaned["duration_flag"].any())


if __name__ == "__main__":
    unittest.main()
```

The tests focus on the contract: no private fields, no duplicate IDs, and clear flags for suspicious values.

## 📓 Portfolio Report Outline

| Section | What To Include | What To Avoid |
|---|---|---|
| Problem | "Clean a messy survey export for analysis." | Claims about real customers |
| Raw inspection | Row counts, missing fields, duplicate count | Raw email screenshots |
| Cleaning rules | Mapping, missing handling, outlier flags | Unexplained deletions |
| Output | Public columns and clean row count | Private comments |
| Limitations | Synthetic scope and review needs | Overconfident conclusions |

## ⚠️ Common Mistakes

- Treating the clean CSV as enough without a report.
- Filling missing satisfaction scores with the average.
- Removing outliers without recording the threshold.
- Publishing raw comments that may identify respondents.
- Writing tests only for the happy path and not for privacy boundaries.

## 💡 Reminder

Your portfolio should prove judgment. A smaller honest cleaned dataset is stronger than a polished chart built on hidden assumptions.

## 🧼 Clean-Code Lens

- Keep source-column mapping, category mapping, and public columns explicit.
- Put validation in a function that can run before export.
- Keep private raw text out of public outputs.
- Store thresholds and row counts in the cleaning report.
- Test the behavior that protects trust: duplicates, privacy, flags, and score ranges.

## 🧪 Practice Tasks

1. Export the clean table as `clean-survey.csv`.
2. Export the cleaning report as `cleaning-report.json`.
3. Add a `channel` field with a category map and unknown-label validation.
4. Add a test for invalid satisfaction score `9`.
5. Write a portfolio README paragraph that explains the limitations.

## ✅ Knowledge Check

1. Why does the capstone return both a clean table and a report?
2. Why are `email` and `comment` excluded from public output?
3. Why does the code keep `satisfaction_was_missing`?
4. What does `duration_upper_fence` explain?
5. What do the tests prove about the cleaning contract?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: cleaned.to_csv, index false, public columns only
END

TASK 2
BEGIN
  CONSIDER: json module, report dictionary, write_text
END

TASK 3
BEGIN
  CONSIDER: COLUMN_MAP, CHANNEL_MAP, strip lower map, unknown check
END

TASK 4
BEGIN
  CONSIDER: bad raw text, satisfaction range, ValueError
END

TASK 5
BEGIN
  CONSIDER: synthetic data, cleaning choices, privacy limits, outlier review
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: `DataFrame.drop_duplicates`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html)
- [pandas API reference: `DataFrame.to_csv`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html)

## 🧭 Takeaways

- A clean dataset needs a cleaning report.
- Missing values and outliers should stay explainable.
- Privacy boundaries are part of data quality.
- Tests make cleaning rules easier to trust and maintain.
