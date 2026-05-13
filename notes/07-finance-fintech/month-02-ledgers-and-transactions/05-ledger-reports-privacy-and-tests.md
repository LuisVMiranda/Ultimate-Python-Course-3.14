# Ledger Reports, Privacy, And Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a privacy-aware ledger report.
- Minimize sensitive detail in output.
- Test financial summaries with deterministic fixtures.
- Explain why financial tests should include invariants.
- Separate report formatting from ledger calculation.

## 🧠 Layman Explanation

A report is the version of the ledger you show someone for a purpose. It should answer the question without exposing more personal detail than necessary.

> Key mental model: financial reporting should be useful, traceable, and deliberately limited.

If the report is for a budget review, it may need category totals and transaction counts. It usually does not need every raw note, payee, account hint, or private description.

## 🌍 Why This Matters

Finance software often handles sensitive data. Even beginner examples should practice minimization: use fictional data, show only needed fields, redact private notes, and test the numbers. These habits matter in regulated systems, fintech analytics, internal finance tools, and personal data workflows.

| Report Choice | Safer Default | Why |
|---|---|---|
| Descriptions | Summarize or omit | Descriptions may contain private detail. |
| Account fields | Do not include in beginner reports | Account-like values are sensitive. |
| Counts | Include | Helps reviewers judge report size. |
| Tests | Required for totals | Money bugs are expensive. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Data minimization | Show only what the task needs | Category report without raw notes |
| Redaction | Replace sensitive details | `"PRIVATE"` or `"[redacted]"` |
| Deterministic test | Same input, same expected output | Ledger fixture totals |
| Invariant test | Test a rule that should always hold | Balance equals sum of amounts |

## 💻 Code Example

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from collections import defaultdict
import unittest

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    category: str
    amount: Decimal
    private_note: str = ""


def category_report(transactions: list[Transaction]) -> list[dict[str, str]]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    counts: defaultdict[str, int] = defaultdict(int)

    for item in transactions:
        totals[item.category] += item.amount
        counts[item.category] += 1

    return [
        {
            "category": category,
            "transaction_count": str(counts[category]),
            "total": str(totals[category].quantize(MONEY_PLACES)),
        }
        for category in sorted(totals)
    ]


class LedgerReportTests(unittest.TestCase):
    def test_report_omits_private_notes_and_calculates_totals(self) -> None:
        ledger = [
            Transaction("tx-001", date.fromisoformat("2026-05-01"), "income", Decimal("500.00"), "client name"),
            Transaction("tx-002", date.fromisoformat("2026-05-02"), "food", Decimal("-25.10"), "favorite store"),
            Transaction("tx-003", date.fromisoformat("2026-05-03"), "food", Decimal("-14.90"), "receipt note"),
        ]

        report = category_report(ledger)

        self.assertEqual(
            report,
            [
                {"category": "food", "transaction_count": "2", "total": "-40.00"},
                {"category": "income", "transaction_count": "1", "total": "500.00"},
            ],
        )
        self.assertNotIn("private_note", report[0])


if __name__ == "__main__":
    unittest.main()
```

The test checks both correctness and privacy. It proves the food total is right and that private notes do not appear in the report rows.

## ⚠️ Common Mistakes

- Testing only one happy-path total.
- Printing private notes because they are convenient for debugging.
- Formatting reports inside the same function that parses files.
- Forgetting negative totals for expense categories.
- Treating privacy as a production-only topic instead of a daily habit.

## 💡 Reminder

A good finance report answers a defined question and leaves unnecessary private detail behind.

## 🧼 Clean-Code Lens

- Return structured report rows before choosing Markdown, JSON, or console output.
- Test both numbers and sensitive-field omissions.
- Keep fixtures fictional and small.
- Name tests after the behavior they protect.

## 🧪 Practice Tasks

1. Add a net balance row to the report without including private notes.
2. Write a test for an empty ledger.
3. Add a test proving expense category totals remain negative.
4. Create a Markdown renderer that accepts the structured report rows.

## ✅ Knowledge Check

1. What is data minimization?
2. Why should a report omit private notes by default?
3. What does a deterministic test protect?
4. Why should tests cover both totals and privacy behavior?
5. What is one benefit of returning structured rows before formatting?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: necessary fields only, purpose-limited output
END

CHECK 2
BEGIN
  CONSIDER: financial sensitivity, accidental sharing, logs
END

CHECK 3
BEGIN
  CONSIDER: fixed fixture, expected output, regression
END

CHECK 4
BEGIN
  CONSIDER: correctness plus confidentiality
END

CHECK 5
BEGIN
  CONSIDER: reusable data, separate rendering, easier tests
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [CFPB digital financial records discussion](https://www.consumerfinance.gov/about-us/blog/technology-changing-how-people-access-their-financial-records-share-your-story/)

## 🧭 Takeaways

- Ledger reports should minimize sensitive data.
- Tests should cover privacy behavior, not only math.
- Structured report rows are easier to test and reuse.
- Fictional fixtures keep learning safe and focused.
