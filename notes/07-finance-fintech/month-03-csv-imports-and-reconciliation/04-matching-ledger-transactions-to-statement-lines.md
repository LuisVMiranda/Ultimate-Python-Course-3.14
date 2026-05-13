# 04 - Matching Ledger Transactions to Statement Lines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the purpose of reconciliation matching.
- Match ledger transactions to statement rows by amount and date.
- Separate exact matches from review-needed candidates.
- Avoid matching the same statement row twice.
- Keep matching rules simple enough to test.

## 🧠 Layman Explanation

Reconciliation asks, "Do my records agree with the outside statement?" Matching is like pairing receipts with the lines on a bank statement.

> Key mental model: a matcher should explain why two records match, not merely say that the totals are close.

The examples here are local and fictional. A real regulated finance system would need stronger controls, permissions, and review workflows.

## 🌍 Why This Matters

In work settings, reconciliation catches missing entries, duplicate imports, timing differences, and manual mistakes. A matcher must be careful because a false match can hide a real problem.

| Match Type | Meaning | Action |
|---|---|---|
| Exact match | Same amount and same date | Mark as reconciled. |
| Date-window candidate | Same amount within a small date range | Send to review. |
| Unmatched ledger | Internal record has no statement partner | Investigate source. |
| Unmatched statement | Statement row has no internal partner | Decide whether to record it. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Ledger transaction | Internal record your tool already knows | Compare against statement rows |
| Statement row | Imported outside activity | Confirm or challenge ledger records |
| Date window | Small allowed date difference | Handle posting delays |
| One-to-one match | Each row can only match once | Avoid double-counting |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    posted_on: date
    amount: Decimal
    description: str


@dataclass(frozen=True)
class StatementRow:
    statement_id: str
    posted_on: date
    amount: Decimal
    description: str


def days_apart(left: date, right: date) -> int:
    return abs((left - right).days)


def match_transactions(
    ledger: list[LedgerTransaction],
    statement: list[StatementRow],
    review_window_days: int = 2,
) -> dict[str, list[dict[str, str]]]:
    unused_statement = {row.statement_id: row for row in statement}
    exact: list[dict[str, str]] = []
    review_needed: list[dict[str, str]] = []
    unmatched_ledger: list[dict[str, str]] = []

    for tx in ledger:
        exact_match = next(
            (
                row
                for row in unused_statement.values()
                if row.amount == tx.amount and row.posted_on == tx.posted_on
            ),
            None,
        )
        if exact_match is not None:
            exact.append({"transaction_id": tx.transaction_id, "statement_id": exact_match.statement_id})
            del unused_statement[exact_match.statement_id]
            continue

        candidate = next(
            (
                row
                for row in unused_statement.values()
                if row.amount == tx.amount and days_apart(row.posted_on, tx.posted_on) <= review_window_days
            ),
            None,
        )
        if candidate is not None:
            review_needed.append(
                {
                    "transaction_id": tx.transaction_id,
                    "statement_id": candidate.statement_id,
                    "reason": "same amount within date window",
                }
            )
            continue

        unmatched_ledger.append({"transaction_id": tx.transaction_id, "amount": str(tx.amount)})

    return {
        "exact": exact,
        "review_needed": review_needed,
        "unmatched_ledger": unmatched_ledger,
        "unmatched_statement": [
            {"statement_id": row.statement_id, "amount": str(row.amount)}
            for row in unused_statement.values()
        ],
    }


if __name__ == "__main__":
    ledger_rows = [LedgerTransaction("tx-1", date(2026, 5, 2), Decimal("-82.45"), "Groceries")]
    statement_rows = [StatementRow("stmt-1", date(2026, 5, 2), Decimal("-82.45"), "Fictional grocery")]
    print(match_transactions(ledger_rows, statement_rows))
```

This matcher is intentionally simple. It favors explainable rules over clever fuzzy matching, because beginners should first learn the reconciliation categories clearly.

## ⚠️ Common Mistakes

- Matching by amount alone.
- Matching the same statement row to multiple ledger transactions.
- Treating date-window candidates as confirmed matches.
- Ignoring unmatched statement rows.
- Adding fuzzy description matching before exact rules are tested.

## 💡 Reminder

A reconciliation report is only trustworthy when the matching rules are visible and testable.

## 🧼 Clean-Code Lens

- Use small dataclasses for each record type.
- Keep exact and review-needed rules separate.
- Delete or mark used statement rows to prevent double matches.
- Return structured report sections.
- Use a small date window and document it.

## 🧪 Practice Tasks

1. Add a test where two ledger transactions have the same amount but different dates.
2. Add a `review_window_days=0` option and compare the output.
3. Sort unmatched statement rows by date before reporting.
4. Add a reason for unmatched ledger records.
5. Write a paragraph explaining why candidate matches need human review.

## ✅ Knowledge Check

1. Why is amount-only matching risky?
2. What does the date window help with?
3. Why does the code remove exact statement matches from `unused_statement`?
4. Why are review-needed candidates not deleted from unmatched statement rows here?
5. What makes this matcher easier to test than a fuzzy matcher?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: repeated prices, subscriptions, collisions
END

CHECK 2
BEGIN
  CONSIDER: posting delay, weekends, processing time
END

CHECK 3
BEGIN
  CONSIDER: one-to-one match, double-counting prevention
END

CHECK 4
BEGIN
  CONSIDER: not confirmed, reviewer decision, evidence remains
END

CHECK 5
BEGIN
  CONSIDER: explicit rules, deterministic output, small cases
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Reconciliation compares internal records against imported statement activity.
- Exact matches and review-needed candidates are different categories.
- One statement row should not be matched twice.
- Simple rules are easier to explain, audit, and test.
