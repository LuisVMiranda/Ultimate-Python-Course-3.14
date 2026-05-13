# Data Validation Mental Models And Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data validation in everyday language.
- Describe a data contract before analyzing a file.
- Separate errors, warnings, and assumptions.
- Build a small validation summary with Python and pandas.
- Explain why validation protects privacy, trust, and professional credibility.

## 🧠 Layman Explanation

Data validation is like inspecting ingredients before cooking. If the label says "flour" but the bag contains salt, the recipe does not need a better chef. It needs someone to stop before the cake goes into the oven.

In data work, validation checks whether the dataset is safe enough to use for a specific purpose. It asks plain questions: are the needed columns present, are the values believable, are private details protected, and are there enough rows to support the claim?

> Key mental model: validation is the gate between "we received data" and "we can responsibly use data."

## 🌍 Why This Matters

Analysts are often asked to move fast: refresh a dashboard, summarize survey results, compare monthly sales, or publish an executive brief. Speed becomes dangerous when bad data silently flows into charts and decisions. A single missing column, duplicate customer ID, impossible date, or private comment can damage trust.

Professional data work does not wait for perfect data. It makes data quality visible. The goal is to detect defects early, decide what blocks the work, and document what still needs caution.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Data contract | A written promise about columns and values | Defines what the dataset must contain |
| Validation error | A problem that should stop the workflow | Missing required column or impossible value |
| Validation warning | A problem that may still allow review | Unusual missing-rate or small segment |
| Assumption | A choice the analyst must document | Treating blank region as "Unknown" |
| Evidence | A report of checks that ran | Helps reviewers trust the result |

A useful data contract is specific. Instead of saying "the data should be clean," say: `ticket_id` must be unique, `priority` must be one of four allowed values, and `first_reply_hours` cannot be negative.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {"ticket_id", "team", "priority", "first_reply_hours"}


@dataclass(frozen=True)
class CheckResult:
    name: str
    level: str
    message: str


def validate_support_frame(frame: pd.DataFrame) -> list[CheckResult]:
    results: list[CheckResult] = []
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        results.append(
            CheckResult(
                name="required_columns",
                level="error",
                message="Missing column(s): " + ", ".join(sorted(missing)),
            )
        )
        return results

    clean = frame.copy()
    clean["first_reply_hours"] = pd.to_numeric(
        clean["first_reply_hours"],
        errors="coerce",
    )

    if clean["ticket_id"].duplicated().any():
        results.append(
            CheckResult("ticket_id_unique", "error", "ticket_id must be unique.")
        )
    if clean["first_reply_hours"].isna().any():
        results.append(
            CheckResult("reply_hours_numeric", "error", "Reply hours must be numeric.")
        )
    if (clean["first_reply_hours"] < 0).any():
        results.append(
            CheckResult("reply_hours_range", "error", "Reply hours cannot be negative.")
        )

    urgent_share = clean["priority"].eq("Urgent").mean()
    if urgent_share > 0.50:
        results.append(
            CheckResult("urgent_share", "warning", "More than half of tickets are urgent.")
        )

    if not results:
        results.append(CheckResult("dataset_ready", "ok", "No blocking issues found."))
    return results


sample = pd.DataFrame(
    [
        {"ticket_id": "T-100", "team": "Billing", "priority": "Normal", "first_reply_hours": "2.5"},
        {"ticket_id": "T-101", "team": "Support", "priority": "Urgent", "first_reply_hours": "1.0"},
        {"ticket_id": "T-101", "team": "Support", "priority": "Urgent", "first_reply_hours": "3.0"},
    ]
)

for result in validate_support_frame(sample):
    print(f"{result.level.upper()}: {result.name} - {result.message}")
```

This example does not "clean away" defects silently. It reports them so a person can decide whether the analysis should stop, continue with warnings, or request corrected data.

## ⚠️ Common Mistakes

- Checking values only after a dashboard already looks suspicious.
- Treating warnings and errors as the same thing.
- Dropping bad rows without recording what was dropped.
- Letting private fields appear in quality reports.
- Writing validation rules in one notebook cell that nobody can reuse.

## 💡 Reminder

Before analyzing, write the contract: required columns, allowed values, impossible values, privacy boundaries, and warning thresholds.

## 🧼 Clean-Code Lens

- Name every check after the rule it protects.
- Return structured results instead of printing inside every check.
- Keep validation separate from charting and reporting.
- Fail early on missing required columns.
- Report aggregate counts, not raw private rows, in public outputs.

## 🧪 Practice Tasks

1. Add a rule that warns when fewer than five rows are present.
2. Add a rule that rejects blank team names.
3. Add a `contract_version` string to the validation report.
4. Explain which checks should stop a weekly dashboard refresh.
5. Write a short stakeholder note describing one warning without blaming the data provider.

## ✅ Knowledge Check

1. What is the difference between receiving data and validating data?
2. Why should missing required columns usually stop the workflow?
3. In the code example, why does `to_numeric(..., errors="coerce")` help validation?
4. What private information should not appear in a public validation report?
5. Why is a warning sometimes better than silently fixing a value?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: contract, required columns, numeric conversion, aggregate reporting
  WATCH: warnings do not always mean failure
END

PRACTICE
BEGIN
  ADD: row count check, blank team check, contract version
  DESCRIBE: stop conditions, stakeholder wording, no raw private rows
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [pandas documentation: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: pandas.to_numeric](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)

## 🧭 Takeaways

- Data validation turns trust into checkable evidence.
- Errors should block unsafe analysis; warnings should invite review.
- Good validation protects decisions, teammates, users, and portfolio credibility.
