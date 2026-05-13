# Ingestion, Cleaning, And Feature Pipeline

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Load synthetic account data with an explicit schema expectation.
- Block private-looking columns before analysis.
- Convert raw values into typed, analysis-ready columns.
- Create simple features without hiding business assumptions.
- Keep ingestion, cleaning, and feature creation separate.

## 🧠 Layman Explanation

Raw data is like groceries still in the bags. You cannot cook responsibly until you check what you have, remove spoiled items, and prepare ingredients in a predictable way.

In data analysis, ingestion means reading the data. Cleaning means fixing or rejecting bad values. Feature creation means building useful analysis columns, such as a risk score, from the cleaned data.

> Key mental model: never calculate portfolio findings from data that has not passed an explicit preparation step.

## 🌍 Why This Matters

Real analysis pipelines often break because one column changed, a blank value appeared, or a private column was added to a file. Professional analysts fail early and clearly. They do not let unsafe data flow into a polished report.

This lesson uses pandas because it is a common tool for analyst roles. The habits matter more than the library: check columns, coerce types intentionally, validate ranges, and keep assumptions visible.

## 📚 Concept Walkthrough

| Stage | What Happens | Failure To Catch |
|---|---|---|
| Ingest | Read CSV into a DataFrame | Missing file or wrong delimiter |
| Contract check | Confirm required columns | Changed export schema |
| Privacy check | Reject private-looking fields | Names or emails in public project |
| Cleaning | Convert and validate types | Text inside numeric columns |
| Feature creation | Add analysis columns | Hidden scoring assumptions |

The feature in this lesson is a simple retention risk score. It is not a machine learning model. It is a transparent portfolio metric that helps learners explain the logic.

## 💻 Code Example

```python
from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {
    "account_id",
    "segment",
    "monthly_revenue",
    "support_tickets",
    "usage_score",
    "renewed",
}
PRIVATE_HINTS = ("name", "email", "phone", "address", "comment")


def private_columns(columns: list[str]) -> list[str]:
    return [
        column
        for column in columns
        if any(hint in column.lower() for hint in PRIVATE_HINTS)
    ]


def validate_contract(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    private = private_columns(list(frame.columns))
    if private:
        raise ValueError(f"Private columns are not allowed: {private}")


def prepare_accounts(frame: pd.DataFrame) -> pd.DataFrame:
    validate_contract(frame)
    clean = frame.copy()

    clean["account_id"] = clean["account_id"].astype(str).str.strip()
    clean["segment"] = clean["segment"].astype(str).str.strip()
    clean["monthly_revenue"] = pd.to_numeric(clean["monthly_revenue"], errors="coerce")
    clean["support_tickets"] = pd.to_numeric(clean["support_tickets"], errors="coerce")
    clean["usage_score"] = pd.to_numeric(clean["usage_score"], errors="coerce")
    clean["renewed"] = clean["renewed"].astype(str).str.lower().map({"yes": True, "no": False})

    if clean[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Required columns contain missing or unparseable values.")
    if clean["account_id"].duplicated().any():
        raise ValueError("Account identifiers must be unique.")
    if (clean["monthly_revenue"] < 0).any() or (clean["support_tickets"] < 0).any():
        raise ValueError("Revenue and ticket counts cannot be negative.")
    if ((clean["usage_score"] < 0) | (clean["usage_score"] > 100)).any():
        raise ValueError("Usage score must be between 0 and 100.")

    clean["retention_risk_score"] = (
        (100 - clean["usage_score"]) * 0.5
        + clean["support_tickets"].clip(upper=10) * 3
        + (~clean["renewed"]).astype(int) * 20
    ).round(1)
    return clean


raw = pd.DataFrame(
    [
        {"account_id": "A-100", "segment": "Enterprise", "monthly_revenue": "1400", "support_tickets": "8", "usage_score": "62", "renewed": "yes"},
        {"account_id": "A-101", "segment": "Startup", "monthly_revenue": "300", "support_tickets": "2", "usage_score": "88", "renewed": "yes"},
        {"account_id": "A-102", "segment": "Enterprise", "monthly_revenue": "1800", "support_tickets": "11", "usage_score": "55", "renewed": "no"},
    ]
)

prepared = prepare_accounts(raw)
print(prepared[["account_id", "segment", "retention_risk_score"]])
```

The score is intentionally simple. A reviewer can see the ingredients and challenge the assumptions. That is better for a learning portfolio than a mysterious metric that nobody can explain.

## ⚠️ Common Mistakes

- Calling `read_csv` and immediately charting without validating columns.
- Silently filling missing values that should stop publication.
- Treating private columns as harmless because the dataset is "just for practice."
- Creating a risk score without documenting how it is calculated.
- Mixing file reading, cleaning, scoring, and reporting in one long function.

## 💡 Reminder

A clean DataFrame is not just tidy. It is data that has passed named checks.

## 🧼 Clean-Code Lens

- Put contract checks in their own function.
- Return a new prepared DataFrame instead of mutating the caller's object.
- Use explicit conversions with `errors="coerce"` and then check for failures.
- Keep score formulas small enough to review.
- Reject invalid data before writing outputs.

## 🧪 Practice Tasks

1. Add an allowed segment list and reject unknown segments.
2. Add a `revenue_band` feature.
3. Write a test idea for duplicate account identifiers.
4. Change the risk score weights and describe the business tradeoff.
5. Add a privacy hint for free-text notes.

## ✅ Knowledge Check

1. Why does the pipeline check private columns before cleaning?
2. What does `errors="coerce"` help you detect?
3. Why should account IDs be unique in this example?
4. What makes the risk score explainable?
5. Why should cleaning and reporting be separate functions?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: privacy before output, coercion, uniqueness, transparent formula, separation
  WATCH: silent cleaning can hide data contract problems
END

PRACTICE
BEGIN
  ADD: allowed values, revenue band, duplicate test, documented weights
  REJECT: unknown segment, private note fields
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas user guide: IO tools](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)
- [pandas user guide: Working with missing data](https://pandas.pydata.org/pandas-docs/stable/user_guide/missing_data.html)

## 🧭 Takeaways

- Ingestion, cleaning, and feature creation are separate responsibilities.
- Privacy checks should happen before data reaches reports.
- Explainable features make portfolio analysis easier to trust.
