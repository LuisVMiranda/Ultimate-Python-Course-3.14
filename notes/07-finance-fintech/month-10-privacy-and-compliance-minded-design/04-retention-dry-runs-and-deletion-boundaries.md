# Retention Dry-Runs and Deletion Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain retention rules in plain language.
- Build a dry-run retention plan for fictional finance records.
- Separate "plan" from "delete" so scripts are safer to review.
- Treat deletion as a boundary that needs policy, authorization, and logs.

## 🧠 Layman Explanation

Retention is a clean-out schedule. Some papers must be kept for a defined reason. Some should be removed when they are no longer needed. A good system does not guess. It follows a written rule and shows the plan before taking action.

In this course, deletion examples stay dry-run-first. They describe what would happen. They do not erase learner files automatically.

> Key mental model: a retention script should explain its plan before it changes anything.

## 🌍 Why This Matters

Keeping financial data forever can increase privacy risk, storage cost, review burden, and breach impact. Deleting data without authorization can break audits, investigations, customer support, tax obligations, or legal holds.

Professional retention work balances both sides:

| Risk | Example | Safer Engineering Habit |
|---|---|---|
| Over-retention | Keeping old raw exports forever | Define retention days by dataset |
| Premature deletion | Removing records needed for audit | Check legal hold and policy status |
| Hidden deletion | Script silently removes files | Produce dry-run plan and logs |
| Broad matching | Deletes every `.csv` in a folder | Use explicit manifests and boundaries |

## 📚 Concept Walkthrough

| Term | Plain Meaning | Python Design Choice |
|---|---|---|
| Retention period | How long data should stay | `retention_days` field |
| Legal hold | A stop sign for deletion | `legal_hold` boolean |
| Cutoff date | Oldest date allowed by policy | `today - retention_days` |
| Dry run | Preview without mutation | `action = "would_delete"` |
| Evidence report | Reviewable output | JSON plan with reasons |

## 💻 Code Example

This example builds a retention plan. It does not delete files.

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class DatasetRecord:
    dataset_name: str
    owner: str
    contains_financial_data: bool
    created_on: date
    retention_days: int
    legal_hold: bool


@dataclass(frozen=True)
class RetentionDecision:
    dataset_name: str
    action: str
    reason: str


def decide_retention(record: DatasetRecord, today: date) -> RetentionDecision:
    if record.retention_days < 1:
        raise ValueError("retention_days must be positive")
    if record.legal_hold:
        return RetentionDecision(record.dataset_name, "keep", "legal hold is active")

    cutoff = today - timedelta(days=record.retention_days)
    if record.created_on <= cutoff:
        return RetentionDecision(
            record.dataset_name,
            "would_delete",
            f"created on {record.created_on.isoformat()} is outside retention window",
        )

    return RetentionDecision(record.dataset_name, "keep", "inside retention window")


def build_retention_plan(records: list[DatasetRecord], today: date) -> list[RetentionDecision]:
    return [decide_retention(record, today) for record in records]


if __name__ == "__main__":
    records = [
        DatasetRecord("raw-import-april.csv", "finance", True, date(2026, 4, 1), 30, False),
        DatasetRecord("audit-evidence.json", "finance", True, date(2026, 1, 10), 365, False),
        DatasetRecord("dispute-case.csv", "support", True, date(2026, 1, 10), 30, True),
    ]
    for decision in build_retention_plan(records, today=date(2026, 5, 5)):
        print(decision)
```

The output is review evidence. A separate, authorized process would be needed before real deletion.

## ⚠️ Common Mistakes

- Combining selection and deletion in one unreviewed function.
- Ignoring legal holds or investigation flags.
- Using file age alone when policy depends on dataset type.
- Deleting raw data but forgetting derived reports or exports.
- Logging full sensitive file paths or customer identifiers in public logs.

## 💡 Reminder

Dry-run-first is not bureaucracy. It is how a finance automation tool earns trust.

## 🧼 Clean-Code Lens

- Keep deletion decisions pure and testable.
- Store reasons with every retention action.
- Include legal hold fields in the decision model.
- Use exact dataset manifests instead of broad filesystem searches.
- Keep real deletion outside beginner examples unless an instructor-only safe lab is designed.

## 🧪 Practice Tasks

1. Add a `dataset_type` field and use different retention periods for raw imports and reports.
2. Add a summary count for `keep` and `would_delete`.
3. Reject records with future `created_on` dates.
4. Explain why legal holds override ordinary retention age.

## ✅ Knowledge Check

1. Why should retention tools produce a dry-run plan first?
2. What is the danger of deleting based only on file extension?
3. Why does a legal hold change the retention decision?
4. What should every retention decision include besides the action?
5. Why can derived reports also require retention review?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: dataset_type
  MAP: type to retention days
  WATCH: unknown type
END

TASK 2
BEGIN
  LOOP: decisions
  COUNT: action values
END

TASK 3
BEGIN
  IF created_on greater than today
  RAISE: validation error
END

TASK 4
BEGIN
  CONSIDER: audit, dispute, investigation, policy
  WATCH: ordinary age rule
END
```

## 🔗 Resources

- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Retention design protects against both keeping too much and deleting too early.
- Dry-run retention plans are safer than hidden mutation.
- Legal hold and policy fields belong in the data model.
- Retention reports should include reasons, not only actions.
