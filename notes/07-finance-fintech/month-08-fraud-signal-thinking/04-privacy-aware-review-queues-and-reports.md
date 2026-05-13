# 04 - Privacy-Aware Review Queues And Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why suspicious-transaction reports should minimize data.
- Build a review queue from flags without exposing every raw field.
- Mask account and transaction identifiers.
- Write JSON reports with clear educational limits.
- Separate internal facts from shareable summaries.

## 🧠 Layman Explanation

A review report is like a front desk note. It should tell the reviewer enough to act, but it should not leave private paperwork sitting in the hallway.

> Key mental model: a useful report is not the same as a complete data dump.

In finance work, details such as account IDs, merchant names, transaction IDs, dates, and amounts can all be sensitive. A course project should practice minimizing them even when the data is fictional.

## 🌍 Why This Matters

Privacy-aware reports reduce harm when files are shared, emailed, committed to source control, or used in demonstrations. They also make the review queue easier to scan because each item contains the reason, priority, and only the fields needed for the next step.

| Report Field | Keep, Mask, Or Omit | Reason |
|---|---|---|
| Reason code | Keep | Reviewer needs the rule explanation |
| Severity | Keep | Helps queue sorting |
| Account ID | Mask | Account-like values are sensitive |
| Transaction ID | Mask | Prevents unnecessary record exposure |
| Full merchant text | Usually omit | Can reveal private behavior |
| Raw notes | Omit | Free text can leak sensitive details |

## 📚 Concept Walkthrough

A privacy-aware review queue has three jobs:

| Job | Python Habit |
|---|---|
| Preserve traceability | Keep stable reason codes |
| Reduce exposed data | Mask or omit sensitive fields |
| Stay reproducible | Sort queue rows before writing |

The original validated transactions should stay in controlled local fixtures. The report should be a minimized view.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


@dataclass(frozen=True)
class ReviewQueueItem:
    masked_subject: str
    masked_account: str
    reason_code: str
    severity: str
    explanation: str


def mask_identifier(identifier: str, visible: int = 4) -> str:
    clean = identifier.strip().upper()
    if len(clean) <= visible:
        return "*" * len(clean)
    return f"{'*' * (len(clean) - visible)}{clean[-visible:]}"


def build_queue_item(flag: ReviewFlag) -> ReviewQueueItem:
    return ReviewQueueItem(
        masked_subject=mask_identifier(flag.subject_id),
        masked_account=mask_identifier(flag.account_id),
        reason_code=flag.reason_code,
        severity=flag.severity,
        explanation=flag.explanation,
    )


def severity_rank(severity: str) -> int:
    ranks = {"high": 0, "medium": 1, "low": 2}
    return ranks.get(severity, 9)


def build_review_report(flags: list[ReviewFlag]) -> dict[str, object]:
    queue = [build_queue_item(flag) for flag in flags]
    queue.sort(key=lambda item: (severity_rank(item.severity), item.reason_code, item.masked_subject))
    return {
        "report_type": "educational_suspicious_transaction_review",
        "limits": [
            "Flags are review prompts, not fraud conclusions.",
            "The report uses fictional local data only.",
            "Masked identifiers are included only for classroom traceability.",
        ],
        "flag_count": len(queue),
        "queue": [asdict(item) for item in queue],
    }


def write_report(report: dict[str, object], path: Path) -> None:
    path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


flags = [
    ReviewFlag("TXN-1001", "ACCT-DEMO-99", "HIGH_AMOUNT_REVIEW", "medium", "Amount meets review threshold."),
    ReviewFlag("ACCT-DEMO-99:2026-05-05", "ACCT-DEMO-99", "DAILY_VELOCITY_REVIEW", "high", "Daily activity needs review."),
]
report = build_review_report(flags)
print(json.dumps(report, indent=2, sort_keys=True))
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Dumping full transactions | Exposes more data than needed | Write a minimized queue |
| Masking inconsistently | Reviewers cannot compare safely | Use one helper function |
| Omitting report limits | Readers may overtrust flags | State educational boundaries |
| Sorting by original input | Output changes with file order | Sort by severity and reason |
| Including free-text notes | Notes may contain private data | Keep explanations controlled |

## 💡 Reminder

Privacy is a design habit, not a cleanup step after the report is already written.

## 🧼 Clean-Code Lens

- Convert internal flags into separate report items.
- Mask identifiers before serialization.
- Keep report explanations controlled and non-accusatory.
- Use `sort_keys=True` for stable JSON output.
- Write reports to explicit local paths.

## 🧪 Practice Tasks

1. Add a `created_by` metadata field with a fictional tool name.
2. Add a rule that rejects unknown severity values before reporting.
3. Explain why raw merchant descriptions are omitted from this report.
4. Add a test case for a very short identifier.
5. Sort flags by account after severity and compare the output.

## ✅ Knowledge Check

1. Why should a review report avoid dumping all raw transaction data?
2. What does `mask_identifier` preserve?
3. Why does the report include a `limits` section?
4. Why is stable JSON useful for tests and audits?
5. What is the difference between an internal flag and a queue item?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: privacy, least data, sharing risk, focused review
END

CHECK 2
BEGIN
  CONSIDER: small suffix, traceability, reduced exposure
END

CHECK 3
BEGIN
  CONSIDER: no accusation, fictional data, educational tool
END

CHECK 4
BEGIN
  CONSIDER: deterministic diff, repeatable tests, review history
END

CHECK 5
BEGIN
  CONSIDER: full internal record, minimized external view
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [FTC Consumer Advice: How To Avoid a Scam](https://consumer.ftc.gov/articles/how-avoid-scam)

## 🧭 Takeaways

- Review queues should be useful without being data dumps.
- Masking helps preserve traceability while reducing exposure.
- Reports should clearly state that flags are not fraud conclusions.
- Stable JSON output makes review and testing easier.
