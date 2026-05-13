# Business Rules Cross-Field Checks And Thresholds

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain business rules and cross-field checks in everyday language.
- Validate relationships between columns.
- Use thresholds to classify warnings.
- Design checks that are useful without being brittle.
- Explain validation findings in a professional, non-alarmist way.

## 🧠 Layman Explanation

Some data only makes sense when two or more fields agree with each other. A closed ticket should usually have a close date. A refund should not be larger than the original payment. A delivery date should not happen before the order date.

These are cross-field checks. They compare values across columns to see whether the row tells a coherent story.

> Key mental model: a row should make sense as a story, not just as separate cells.

## 🌍 Why This Matters

Real business data has rules that generic type checks cannot understand. A number can be numeric and still impossible. A date can parse and still contradict another date. A category can be allowed and still not fit the rest of the row.

Good analysts learn enough about the domain to write useful checks. They also avoid pretending every unusual row is wrong. Some rules should fail the data; others should warn a human to review context.

## 📚 Concept Walkthrough

| Rule Type | Example | Severity |
|---|---|---|
| Range rule | `reply_hours` cannot be negative | Error |
| Cross-field rule | closed tickets need `closed_date` | Error or warning |
| Sequence rule | `closed_date` cannot be before `opened_date` | Error |
| Threshold rule | more than 20% missing close dates | Warning |
| Drift rule | urgent share doubled from normal baseline | Warning |

Thresholds should be chosen for the decision. A small training dataset may tolerate more missing values than a weekly executive dashboard.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class RuleFinding:
    level: str
    rule: str
    affected_rows: int
    message: str


def check_business_rules(frame: pd.DataFrame) -> list[RuleFinding]:
    clean = frame.copy()
    clean["opened_date"] = pd.to_datetime(clean["opened_date"], errors="coerce")
    clean["closed_date"] = pd.to_datetime(clean["closed_date"], errors="coerce")
    clean["reply_hours"] = pd.to_numeric(clean["reply_hours"], errors="coerce")
    clean["status"] = clean["status"].astype("string").str.strip()

    findings: list[RuleFinding] = []

    negative_reply = clean["reply_hours"] < 0
    if negative_reply.any():
        findings.append(
            RuleFinding("error", "reply_hours_non_negative", int(negative_reply.sum()), "Reply time cannot be negative.")
        )

    closed_without_date = clean["status"].eq("closed") & clean["closed_date"].isna()
    if closed_without_date.any():
        findings.append(
            RuleFinding("error", "closed_ticket_has_close_date", int(closed_without_date.sum()), "Closed tickets need a close date.")
        )

    close_before_open = clean["closed_date"].notna() & (clean["closed_date"] < clean["opened_date"])
    if close_before_open.any():
        findings.append(
            RuleFinding("error", "close_after_open", int(close_before_open.sum()), "Close date cannot be before open date.")
        )

    missing_reply_rate = float(clean["reply_hours"].isna().mean())
    if missing_reply_rate > 0.20:
        findings.append(
            RuleFinding("warning", "reply_hours_missing_rate", int(clean["reply_hours"].isna().sum()), "More than 20% of reply times are missing.")
        )

    urgent_share = float(clean["priority"].eq("Urgent").mean())
    if urgent_share > 0.40:
        findings.append(
            RuleFinding("warning", "urgent_share_review", int(clean["priority"].eq("Urgent").sum()), "Urgent ticket share is unusually high.")
        )

    return findings


tickets = pd.DataFrame(
    [
        {"status": "closed", "priority": "Normal", "opened_date": "2026-04-01", "closed_date": "2026-04-02", "reply_hours": "3"},
        {"status": "closed", "priority": "Urgent", "opened_date": "2026-04-03", "closed_date": "", "reply_hours": "1"},
        {"status": "open", "priority": "Urgent", "opened_date": "2026-04-04", "closed_date": "", "reply_hours": "-2"},
        {"status": "pending", "priority": "Urgent", "opened_date": "2026-04-05", "closed_date": "", "reply_hours": ""},
    ]
)

for finding in check_business_rules(tickets):
    print(f"{finding.level.upper()}: {finding.rule} - {finding.affected_rows} row(s)")
```

The checks avoid printing raw ticket IDs. A private operational report could include row references for authorized reviewers, but a public portfolio report should stay aggregate.

## ⚠️ Common Mistakes

- Writing only column-level checks and missing row-level contradictions.
- Choosing warning thresholds without explaining why.
- Failing every unusual row even when the data may need human review.
- Letting validation messages sound more certain than the evidence supports.
- Reporting raw customer records in a general quality summary.

## 💡 Reminder

Business rules should be strict enough to prevent bad decisions and humble enough to leave room for real-world exceptions.

## 🧼 Clean-Code Lens

- Put each business rule in a named boolean mask.
- Convert dates and numbers before comparing fields.
- Use error severity for impossible or contract-breaking data.
- Use warning severity for unusual patterns that need review.
- Keep thresholds close to the documented business reason.

## 🧪 Practice Tasks

1. Add a rule that open tickets must not have a `closed_date`.
2. Add a warning when average reply time is above a service target.
3. Add a rule that `status="closed"` and `priority="Urgent"` requires extra review instead of automatic failure.
4. Write a stakeholder-friendly message for a high urgent-share warning.
5. Explain one case where an unusual row should not be deleted automatically.

## ✅ Knowledge Check

1. What makes a cross-field check different from a type check?
2. Why can a parsed date still be invalid for the business rule?
3. When should a finding be a warning instead of an error?
4. Why should thresholds be documented?
5. Why should public reports avoid raw row details?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: relationships, date sequence, severity, documented threshold, privacy
  WATCH: unusual does not always mean wrong
END

PRACTICE
BEGIN
  ADD: open-with-close-date rule, reply target warning, urgent closed review
  WRITE: neutral stakeholder wording, do-not-delete example
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: datetime](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas API reference: pandas.to_datetime](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)
- [pandas API reference: DataFrame.isna](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html)

## 🧭 Takeaways

- Cross-field checks validate whether each row tells a coherent story.
- Thresholds turn fuzzy concern into reviewable policy.
- Good validation language is precise, calm, and privacy-aware.
