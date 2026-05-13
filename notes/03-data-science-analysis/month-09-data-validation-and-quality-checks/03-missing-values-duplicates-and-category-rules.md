# Missing Values Duplicates And Category Rules

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain missingness, duplicates, and category drift in beginner-friendly language.
- Measure missing values without hiding them.
- Detect duplicate business identifiers.
- Validate allowed category values.
- Decide when a defect should be an error, warning, or documented assumption.

## 🧠 Layman Explanation

Some data problems are like blank forms, copied forms, or answers that do not match the options. A blank phone number might be acceptable in one report and fatal in another. Two rows with the same order ID might mean an accidental duplicate, or they might mean one order with multiple line items. A new category might be legitimate, or it might be a typo.

Validation helps you pause and ask what the missing, copied, or unfamiliar value means before you calculate.

> Key mental model: common data defects are not just technical issues; they are questions about meaning.

## 🌍 Why This Matters

Dashboards often fail quietly when missing values, duplicates, and category drift are ignored. A support team might undercount open tickets because blank statuses were excluded. A revenue report might double count duplicate invoices. A model-ready dataset might treat `urgent`, `Urgent`, and `URGENT` as three separate categories.

Professional analysts do not pretend these issues never happen. They measure them, classify them, and make the decision trail visible.

## 📚 Concept Walkthrough

| Defect | Plain Meaning | Typical Response |
|---|---|---|
| Missing value | The field is blank or unknown | Count, explain, and decide whether to block |
| Duplicate ID | The same business key appears more than once | Check whether duplicates are allowed |
| Category drift | A value appears outside the allowed list | Normalize or reject after review |
| Blank text | A value exists but contains only spaces | Treat as missing for most contracts |
| Small segment | A group has too few rows to trust | Warn before publishing claims |

The same defect can have different severity in different contexts. Missing `customer_email` may be fine for an aggregate chart, but missing `order_total` may block revenue analysis.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


ALLOWED_PRIORITIES = {"Low", "Normal", "High", "Urgent"}
ALLOWED_STATUSES = {"open", "pending", "closed"}


@dataclass(frozen=True)
class QualityFinding:
    level: str
    rule: str
    count: int
    message: str


def normalize_text_columns(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    clean = frame.copy()
    for column in columns:
        clean[column] = clean[column].astype("string").str.strip()
        clean.loc[clean[column].eq(""), column] = pd.NA
    return clean


def check_common_defects(frame: pd.DataFrame) -> list[QualityFinding]:
    clean = normalize_text_columns(frame, ["ticket_id", "priority", "status"])
    findings: list[QualityFinding] = []

    missing_ticket_ids = int(clean["ticket_id"].isna().sum())
    if missing_ticket_ids:
        findings.append(
            QualityFinding("error", "missing_ticket_id", missing_ticket_ids, "Ticket ID is required.")
        )

    duplicate_ids = int(clean["ticket_id"].duplicated(keep=False).sum())
    if duplicate_ids:
        findings.append(
            QualityFinding("error", "duplicate_ticket_id", duplicate_ids, "Ticket IDs must be unique.")
        )

    unknown_priorities = int((~clean["priority"].isin(ALLOWED_PRIORITIES)).sum())
    if unknown_priorities:
        findings.append(
            QualityFinding("error", "priority_allowed_values", unknown_priorities, "Priority has unknown value(s).")
        )

    unknown_statuses = int((~clean["status"].isin(ALLOWED_STATUSES)).sum())
    if unknown_statuses:
        findings.append(
            QualityFinding("error", "status_allowed_values", unknown_statuses, "Status has unknown value(s).")
        )

    missing_status_share = float(clean["status"].isna().mean())
    if missing_status_share > 0.10:
        findings.append(
            QualityFinding("warning", "status_missing_rate", int(clean["status"].isna().sum()), "More than 10% of statuses are missing.")
        )

    return findings


data = pd.DataFrame(
    [
        {"ticket_id": "T-1", "priority": "Urgent", "status": "open"},
        {"ticket_id": "T-2", "priority": "urgent", "status": "pending"},
        {"ticket_id": "T-2", "priority": "Normal", "status": "closed"},
        {"ticket_id": " ", "priority": "High", "status": " "},
    ]
)

for finding in check_common_defects(data):
    print(f"{finding.level.upper()}: {finding.rule} ({finding.count}) - {finding.message}")
```

This code treats blank strings as missing values before checking duplicates and allowed categories. That prevents spaces from pretending to be real data.

## ⚠️ Common Mistakes

- Counting missing values before trimming blank strings.
- Dropping duplicates without understanding the business key.
- Accepting new categories without deciding whether they are typo, drift, or real change.
- Treating missing values as zero when zero has a real meaning.
- Publishing examples of invalid raw rows that include private identifiers.

## 💡 Reminder

Missing values, duplicates, and categories are not cleanup chores only. They are evidence about how the data was produced.

## 🧼 Clean-Code Lens

- Normalize text before validation.
- Keep allowed values in a named set.
- Count duplicate rows by the business key, not by every column.
- Use percentages for warning thresholds and counts for concrete impact.
- Report defect counts instead of raw private row details.

## 🧪 Practice Tasks

1. Add an allowed `team` list and report unknown teams.
2. Change the duplicate rule so duplicates are checked by `ticket_id` and `source_system` together.
3. Add a warning when a category appears only once.
4. Explain when missing values should block analysis and when they should become a warning.
5. Write a short policy for how category changes should be reviewed.

## ✅ Knowledge Check

1. Why should blank strings be normalized before missing-value checks?
2. What makes a duplicate business key different from a duplicate full row?
3. Why can category drift break a dashboard?
4. Why is it risky to replace missing values with zero by default?
5. What should a public quality report show instead of raw invalid rows?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: whitespace, business keys, allowed sets, meaning of zero, aggregate counts
  WATCH: duplicate rules depend on the table grain
END

PRACTICE
BEGIN
  ADD: team allowed values, composite key, rare category warning
  DESCRIBE: blocking rules, warning rules, category review owner
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [pandas user guide: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas API reference: DataFrame.duplicated](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)
- [pandas API reference: DataFrame.drop_duplicates](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html)

## 🧭 Takeaways

- Missingness, duplicates, and category drift are meaning problems before they are code problems.
- Validation should count and explain defects before cleanup changes the evidence.
- Public reporting should protect people by showing rules and counts, not private rows.
