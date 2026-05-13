# Data Cleaning Mental Models And Audit Trails

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data cleaning as documented decision-making.
- Separate raw, cleaned, and analysis-ready data.
- Create a simple cleaning log for survey rows.
- Identify privacy-sensitive survey fields before publishing.
- Avoid changing data without evidence.

## 🧠 Layman Explanation

Cleaning data is like preparing ingredients before cooking. You do not want dirt in the meal, but you also do not want to throw away good ingredients just because they look unusual. A careful cook trims, labels, and records what changed.

In data work, the raw file is the original evidence. The cleaned table is the version you can analyze safely. The cleaning log explains what changed and why.

> Key mental model: never clean data in a way you cannot explain later.

## 🌍 Why This Matters

Real analysis often starts with messy exports: duplicated responses, inconsistent category labels, blank fields, impossible ages, private emails, and free-text comments. Professional analysts earn trust by showing the cleaning rules, not by pretending the raw file was perfect.

Cleaning is also a privacy boundary. A survey can contain names, emails, complaints, health details, salaries, or other private fields. A clean public dataset should use the least data needed for the question.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Raw data | The original file | Keep as evidence and do not overwrite |
| Cleaned data | Corrected and standardized table | Use for analysis after documented rules |
| Analysis-ready data | Cleaned data shaped for a specific question | Use for charts, summaries, or models |
| Audit trail | A record of decisions | Makes work reviewable and repeatable |
| Data contract | Expected columns and rules | Prevents quiet wrong analysis |

## 💻 Code Example

```python
from io import StringIO
from typing import Any

import pandas as pd


RAW_SURVEY = """response_id,submitted_at,email,age,satisfaction,department,comment
R001,2026-04-01,a@example.com,29,5,Support,Fast answer
R002,2026-04-01,b@example.com,,4,support,Helpful
R003,2026-04-02,c@example.com,150,2,Billing,Too slow
R003,2026-04-02,c@example.com,150,2,Billing,Too slow
"""


REQUIRED_COLUMNS = {
    "response_id",
    "submitted_at",
    "email",
    "age",
    "satisfaction",
    "department",
    "comment",
}


def load_raw_survey(csv_text: str) -> pd.DataFrame:
    raw = pd.read_csv(StringIO(csv_text), dtype=str)
    missing_columns = REQUIRED_COLUMNS.difference(raw.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Survey export is missing required columns: {missing}")
    return raw.copy()


def inspect_raw_survey(raw: pd.DataFrame) -> dict[str, Any]:
    duplicate_count = int(raw["response_id"].duplicated().sum())
    blank_counts = raw.replace("", pd.NA).isna().sum().astype(int).to_dict()
    private_columns = [column for column in raw.columns if column in {"email", "comment"}]

    return {
        "row_count": int(len(raw)),
        "duplicate_response_ids": duplicate_count,
        "blank_counts": blank_counts,
        "private_columns": private_columns,
        "first_cleaning_decisions": [
            "Keep the raw export unchanged.",
            "Remove duplicate response IDs after review.",
            "Do not publish email or raw comment fields.",
            "Investigate impossible ages before analysis.",
        ],
    }


raw_survey = load_raw_survey(RAW_SURVEY)
inspection = inspect_raw_survey(raw_survey)
print(inspection)
```

This code does not clean the data yet. It records what needs attention. That is the right first step because cleaning before inspection can hide the original problem.

## 🧾 Simple Audit Trail Pattern

| Cleaning Decision | Evidence | Safer Action |
|---|---|---|
| Duplicate response ID exists | `duplicated()` count is greater than zero | Keep first response or review timestamp rule |
| Age is blank | `isna()` count after converting blanks | Keep missing marker until a rule is chosen |
| Age is 150 | Outside expected survey range | Flag as suspicious, do not silently delete |
| Email exists | Private field | Exclude from public output |

## ⚠️ Common Mistakes

- Overwriting the raw file with the cleaned file.
- Removing rows before counting what was removed.
- Treating every unusual value as wrong.
- Publishing survey comments or emails in a portfolio screenshot.
- Saying "cleaned data" without listing the cleaning rules.

## 💡 Reminder

Cleaning starts with inspection. Make the problem visible before you change the table.

## 🧼 Clean-Code Lens

- Keep loading, inspection, cleaning, and reporting in separate functions.
- Use named constants for required columns and private fields.
- Return dictionaries or small tables that can be tested.
- Keep raw data immutable by convention: read it, copy it, then clean the copy.
- Record every assumption that affects rows or columns.

## 🧪 Practice Tasks

1. Add a `submitted_at` date-range check to the inspection report.
2. Add `department` value counts to the inspection report.
3. Add a `suspicious_age_count` field without deleting any row.
4. Write three cleaning decisions for a survey that includes salary data.
5. Explain why `email` and `comment` should not appear in a public dataset by default.

## ✅ Knowledge Check

1. What is the difference between raw data and cleaned data?
2. Why is an audit trail useful in data cleaning?
3. Which field in the sample is private and should not be published?
4. Why should out-of-range age values be flagged before deletion?
5. What does a required-column check protect against?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: to_datetime, min date, max date, errors raise
END

TASK 2
BEGIN
  CONSIDER: department, value_counts, inconsistent labels
END

TASK 3
BEGIN
  CONSIDER: to_numeric, age less than 13, age greater than 100
END

TASK 4
BEGIN
  CONSIDER: privacy, missingness, ranges, aggregate reporting
END

TASK 5
BEGIN
  CONSIDER: least data, identifiers, free text risk
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [pandas User Guide: IO tools](https://pandas.pydata.org/docs/user_guide/io.html)
- [pandas User Guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)

## 🧭 Takeaways

- Cleaning data is a chain of reviewable decisions.
- Raw data should remain available as the original evidence.
- A cleaning log protects trust, reproducibility, and privacy.
- The safest first cleaning step is often inspection, not mutation.
