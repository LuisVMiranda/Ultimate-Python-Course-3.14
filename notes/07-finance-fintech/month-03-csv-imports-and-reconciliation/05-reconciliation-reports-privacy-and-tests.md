# 05 - Reconciliation Reports, Privacy, and Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a reconciliation report with clear sections.
- Redact private descriptions in broad output.
- Test report counts and categories with `unittest`.
- Explain why financial reports need privacy minimization.
- Keep report generation separate from import and matching logic.

## 🧠 Layman Explanation

A reconciliation report should answer, "What matched, what did not, and what needs review?" It should not expose every private detail to everyone who sees the report.

> Key mental model: a good finance report is specific enough to act on and restrained enough to share safely.

This lesson uses fictional data, but the privacy habit is real: reports should include only the details needed for their audience.

## 🌍 Why This Matters

Finance reports often move through email, tickets, spreadsheets, and meetings. Over-sharing descriptions, account hints, notes, or IDs can create privacy and compliance problems.

| Report Section | Purpose | Privacy Habit |
|---|---|---|
| Summary counts | Give status quickly | No descriptions needed. |
| Exact matches | Show completed reconciliation | IDs only are often enough. |
| Review needed | Guide human review | Use short previews. |
| Unmatched rows | Highlight work remaining | Avoid private notes by default. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Report model | Structured dictionary of report facts | Easy to test and export |
| Redaction | Removing or shortening sensitive text | Protect descriptions in broad reports |
| Assertion | Test statement about expected behavior | Confirm counts and categories |
| Separation of concerns | Keeping stages independent | Import, match, and report can be tested separately |

## 💻 Code Example

```python
from __future__ import annotations

import unittest


def preview_text(value: str, limit: int = 16) -> str:
    clean = " ".join(value.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "..."


def build_reconciliation_report(matches: dict[str, list[dict[str, str]]]) -> dict[str, object]:
    exact = matches.get("exact", [])
    review_needed = matches.get("review_needed", [])
    unmatched_ledger = matches.get("unmatched_ledger", [])
    unmatched_statement = matches.get("unmatched_statement", [])

    return {
        "summary": {
            "exact_count": len(exact),
            "review_needed_count": len(review_needed),
            "unmatched_ledger_count": len(unmatched_ledger),
            "unmatched_statement_count": len(unmatched_statement),
        },
        "exact": exact,
        "review_needed": [
            {
                "transaction_id": row["transaction_id"],
                "statement_id": row["statement_id"],
                "reason": row["reason"],
            }
            for row in review_needed
        ],
        "unmatched_ledger": [
            {
                "transaction_id": row["transaction_id"],
                "amount": row["amount"],
                "description_preview": preview_text(row.get("description", "")),
            }
            for row in unmatched_ledger
        ],
        "unmatched_statement": [
            {
                "statement_id": row["statement_id"],
                "amount": row["amount"],
                "description_preview": preview_text(row.get("description", "")),
            }
            for row in unmatched_statement
        ],
    }


class ReconciliationReportTests(unittest.TestCase):
    def test_report_counts_and_redacts_long_descriptions(self) -> None:
        matches = {
            "exact": [{"transaction_id": "tx-1", "statement_id": "stmt-1"}],
            "review_needed": [],
            "unmatched_ledger": [
                {
                    "transaction_id": "tx-2",
                    "amount": "-42.10",
                    "description": "Fictional private pharmacy purchase",
                }
            ],
            "unmatched_statement": [],
        }

        report = build_reconciliation_report(matches)

        self.assertEqual(report["summary"]["exact_count"], 1)
        self.assertEqual(report["summary"]["unmatched_ledger_count"], 1)
        preview = report["unmatched_ledger"][0]["description_preview"]
        self.assertEqual(preview, "Fictional privat...")


if __name__ == "__main__":
    unittest.main()
```

The test does not try to prove every finance rule. It protects one important behavior: the report counts are correct and long descriptions are minimized.

## ⚠️ Common Mistakes

- Building reports by printing strings directly instead of returning data.
- Including full descriptions in every report section.
- Testing only the happy path where everything matches.
- Letting report code re-parse CSV files.
- Forgetting that fictional examples still teach real privacy habits.

## 💡 Reminder

Reports are interfaces. Design them for the audience, the task, and the privacy boundary.

## 🧼 Clean-Code Lens

- Keep report builders pure when possible.
- Use structured dictionaries for testable output.
- Redact by default in broad summaries.
- Test counts and sensitive fields.
- Avoid redoing import or matching work in the report layer.

## 🧪 Practice Tasks

1. Add a `generated_at` field using a fixed value passed into the function.
2. Add tests for unmatched statement rows.
3. Change the preview limit to 8 characters and update the test.
4. Add a report section named `warnings`.
5. Write a short policy explaining who may see detailed descriptions.

## ✅ Knowledge Check

1. Why should the report builder return data instead of printing directly?
2. What does redaction protect in this lesson?
3. Why test the unmatched sections?
4. Why should report code not re-parse CSV files?
5. What makes summary counts useful during reconciliation review?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: tests, reuse, JSON or Markdown output later
END

CHECK 2
BEGIN
  CONSIDER: purchase details, privacy, least disclosure
END

CHECK 3
BEGIN
  CONSIDER: failure paths, remaining work, review queue
END

CHECK 4
BEGIN
  CONSIDER: separation, repeated side effects, clearer tests
END

CHECK 5
BEGIN
  CONSIDER: quick status, audit review, prioritization
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Consumer Financial Protection Bureau bank accounts resources](https://www.consumerfinance.gov/consumer-tools/bank-accounts/)

## 🧭 Takeaways

- Reconciliation reports need clear sections and privacy boundaries.
- Structured report data is easier to test than printed text.
- Unmatched and review-needed records are the most important parts to protect.
- Tests should cover both report counts and sensitive-field behavior.
