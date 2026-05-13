# Schema Columns And Type Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain schema checks in plain English.
- Validate required and unexpected columns.
- Convert text input into typed analysis columns.
- Report type-conversion failures safely.
- Keep schema validation reusable across scripts and notebooks.

## 🧠 Layman Explanation

A schema is the shape of a table. It says what columns should exist and what kind of values each column should hold. Think of it like a form: if a job application asks for name, email, and years of experience, then a stack of applications without an email field is not ready for review.

CSV files do not truly carry strong types. Dates, numbers, IDs, and categories often arrive as text. Schema validation checks the shape first, then carefully converts values into the types the analysis needs.

> Key mental model: a schema check asks, "Did the file arrive in the shape our analysis was built for?"

## 🌍 Why This Matters

Many professional data failures start with a small shape change: `reply_hours` becomes `first_reply_hours`, a vendor adds a blank column, dates switch format, or a dashboard reads a customer ID as a number and loses leading zeros. Analysts need schema checks because upstream systems change, exports drift, and spreadsheets are edited by humans.

The goal is not to make the file fancy. The goal is to catch incompatible input before it creates believable but wrong output.

## 📚 Concept Walkthrough

| Check | What It Protects | Example Failure |
|---|---|---|
| Required columns | Minimum input needed | `ticket_id` missing |
| Unexpected columns | Contract drift | `customer_email` appears in a public export |
| Numeric conversion | Calculations | `"unknown"` inside `reply_hours` |
| Date conversion | Time filters and trends | `31/02/2026` |
| Identifier type | Traceability | `00124` becomes `124` |

Schema checks should happen before business metrics. If the input shape is wrong, the analysis may still run but answer the wrong question.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {"ticket_id", "team", "opened_date", "reply_hours"}
ALLOWED_COLUMNS = REQUIRED_COLUMNS | {"priority", "status"}


@dataclass(frozen=True)
class SchemaIssue:
    level: str
    field: str
    message: str


def validate_schema(frame: pd.DataFrame) -> list[SchemaIssue]:
    issues: list[SchemaIssue] = []
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    unexpected = set(frame.columns).difference(ALLOWED_COLUMNS)

    for column in sorted(missing):
        issues.append(SchemaIssue("error", column, "Required column is missing."))
    for column in sorted(unexpected):
        issues.append(SchemaIssue("warning", column, "Unexpected column needs review."))

    return issues


def coerce_support_types(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[SchemaIssue]]:
    issues = validate_schema(frame)
    if any(issue.level == "error" for issue in issues):
        return frame.copy(), issues

    clean = frame.copy()
    clean["ticket_id"] = clean["ticket_id"].astype("string").str.strip()
    clean["team"] = clean["team"].astype("string").str.strip()
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="coerce")
    clean["opened_date"] = pd.to_datetime(clean["opened_date"], errors="coerce")

    if clean["ticket_id"].eq("").any():
        issues.append(SchemaIssue("error", "ticket_id", "Ticket IDs cannot be blank."))
    if clean["reply_hours"].isna().any():
        issues.append(SchemaIssue("error", "reply_hours", "Reply hours must be numeric."))
    if clean["opened_date"].isna().any():
        issues.append(SchemaIssue("error", "opened_date", "Dates must parse successfully."))

    return clean, issues


raw = pd.DataFrame(
    [
        {"ticket_id": "001", "team": "Support", "opened_date": "2026-04-10", "reply_hours": "2.5"},
        {"ticket_id": "002", "team": "Billing", "opened_date": "not-a-date", "reply_hours": "3"},
        {"ticket_id": "003", "team": "Ops", "opened_date": "2026-04-11", "reply_hours": "unknown"},
    ]
)

typed, schema_issues = coerce_support_types(raw)
for issue in schema_issues:
    print(f"{issue.level.upper()}: {issue.field} - {issue.message}")
```

The code keeps `ticket_id` as text because IDs are labels, not numbers for math. That protects leading zeros and avoids accidental arithmetic on identifiers.

## ⚠️ Common Mistakes

- Treating IDs as integers because they contain digits.
- Ignoring unexpected columns that may contain private fields.
- Assuming `read_csv` inferred types exactly as intended.
- Converting dates without checking parse failures.
- Letting type-conversion errors appear as long, confusing stack traces for business users.

## 💡 Reminder

Column names answer "what is here?" Type checks answer "can we use it the way we plan to use it?"

## 🧼 Clean-Code Lens

- Store required and allowed columns as named constants.
- Convert IDs to strings and metric fields to numeric types intentionally.
- Return a typed copy instead of mutating the original input.
- Report the column name and rule name for every issue.
- Keep private unexpected columns out of public reports.

## 🧪 Practice Tasks

1. Add a `closed_date` column that is optional but must parse if present.
2. Add a warning when an unexpected column name includes `email`.
3. Add a required `source_system` column and strip extra spaces.
4. Explain why `errors="coerce"` should be followed by an `isna()` check.
5. Write a schema contract in plain English for a monthly sales CSV.

## ✅ Knowledge Check

1. Why is a CSV schema weaker than a database schema?
2. Why should ticket IDs remain strings?
3. What is the risk of ignoring unexpected columns?
4. What does `pd.to_datetime(..., errors="coerce")` make easier to detect?
5. Why should schema checks run before grouping or charting?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: text files, identifiers, private fields, parse failures, early checks
  WATCH: type inference is not a contract
END

PRACTICE
BEGIN
  ADD: optional date parse, email warning, source_system required
  EXPLAIN: coerce then check missing values
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: csv](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [pandas API reference: pandas.to_numeric](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)
- [pandas API reference: pandas.to_datetime](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)
- [pandas user guide: IO tools](https://pandas.pydata.org/docs/user_guide/io.html)

## 🧭 Takeaways

- Schema validation protects the analysis from input drift.
- Type conversion should be explicit, checked, and documented.
- Identifiers, dates, metrics, and private fields each need different validation habits.
