# 02 - Transaction Features And Review Windows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain transaction features in beginner-friendly language.
- Group transactions into bounded review windows.
- Detect repeated activity without scanning forever.
- Normalize merchant and channel fields safely.
- Build a small feature summary from fictional transactions.

## 🧠 Layman Explanation

A transaction feature is a useful detail you extract from raw records. Instead of staring at one row at a time, you ask practical questions: how much was spent today, how many transactions happened on the same account, and whether the merchant names are consistent.

> Key mental model: features turn raw rows into review clues, but they still need human interpretation.

A review window is the time box for a question. "How many transactions happened today?" is safer and clearer than "how many happened at some vague recent time?"

## 🌍 Why This Matters

Fraud-signal systems are easy to make noisy. If a rule checks too much history, it may flag normal behavior. If a rule checks too little, it may miss useful patterns. Bounded review windows make the logic understandable, testable, and less expensive to run.

| Feature | Plain Question | Example Boundary |
|---|---|---|
| Daily count | How many transactions happened today? | Same account, same date |
| Daily total | How much was spent today? | Positive amounts only |
| Merchant repeat | Is the same merchant repeated? | Normalized merchant text |
| Channel mix | Is an unusual channel present? | Allowed channel names |
| Largest amount | Which transaction is biggest? | Per account and day |

## 📚 Concept Walkthrough

Feature code should avoid hidden magic. A reviewer should be able to trace every output back to a small input group.

| Design Choice | Why It Helps |
|---|---|
| Sort records before reporting | Output stays deterministic |
| Group by account and date | Prevents unrelated accounts from mixing |
| Normalize merchant text once | Avoids repeated cleanup rules |
| Use `Decimal` sums | Keeps money-like totals exact |
| Keep windows local and bounded | Reduces privacy and performance risk |

## 💻 Code Example

```python
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


@dataclass(frozen=True)
class DailyFeatures:
    account_id: str
    occurred_on: date
    transaction_count: int
    total_amount: Decimal
    largest_amount: Decimal
    merchants: tuple[str, ...]
    channels: tuple[str, ...]


def normalize_label(raw: str) -> str:
    return " ".join(raw.strip().split()).upper()


def build_daily_features(transactions: list[Transaction]) -> list[DailyFeatures]:
    grouped: dict[tuple[str, date], list[Transaction]] = defaultdict(list)
    for transaction in transactions:
        grouped[(transaction.account_id, transaction.occurred_on)].append(transaction)

    summaries: list[DailyFeatures] = []
    for (account_id, occurred_on), rows in sorted(grouped.items()):
        amounts = [row.amount for row in rows]
        merchants = tuple(sorted({normalize_label(row.merchant) for row in rows}))
        channels = tuple(sorted({row.channel.lower() for row in rows}))
        summaries.append(
            DailyFeatures(
                account_id=account_id,
                occurred_on=occurred_on,
                transaction_count=len(rows),
                total_amount=sum(amounts, Decimal("0.00")),
                largest_amount=max(amounts),
                merchants=merchants,
                channels=channels,
            )
        )
    return summaries


transactions = [
    Transaction("TXN-0001", "ACCT-1", date(2026, 5, 5), "Fictional Cafe", Decimal("18.25"), "card"),
    Transaction("TXN-0002", "ACCT-1", date(2026, 5, 5), "fictional   cafe", Decimal("21.10"), "card"),
    Transaction("TXN-0003", "ACCT-1", date(2026, 5, 5), "Fictional Electronics", Decimal("720.00"), "online"),
    Transaction("TXN-0004", "ACCT-2", date(2026, 5, 5), "Fictional Market", Decimal("44.50"), "card"),
]

for summary in build_daily_features(transactions):
    print(summary)
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Grouping all accounts together | Creates misleading totals | Group by account first |
| Comparing raw merchant spelling | Misses repeated merchants | Normalize labels |
| Using unbounded history | Slower and less explainable | Use clear windows |
| Treating features as conclusions | Encourages overreach | Pair features with review rules |
| Hiding sort order | Makes tests flaky | Sort deterministic outputs |

## 💡 Reminder

Feature engineering should make review easier, not create a secret scoring system.

## 🧼 Clean-Code Lens

- Keep normalization in one small function.
- Store features in immutable dataclasses.
- Use tuple outputs when summaries should not be mutated.
- Group with clear keys such as `(account_id, date)`.
- Avoid cross-account comparisons unless a lesson explicitly explains why.

## 🧪 Practice Tasks

1. Add a `unique_merchant_count` property to the summary.
2. Create a feature for same-day ATM transaction count.
3. Add an empty-list test case and predict the output.
4. Explain why sorting matters for tests.
5. Write a note describing what data should be excluded from a shared report.

## ✅ Knowledge Check

1. What is a transaction feature?
2. Why is a review window important?
3. Why does the example group by both account and date?
4. What problem does `normalize_label` solve?
5. Why should the result list be deterministic?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: extracted clue, raw row to review summary
END

CHECK 2
BEGIN
  CONSIDER: bounded time, explainability, performance, fewer false positives
END

CHECK 3
BEGIN
  CONSIDER: account separation, daily window, no mixed owners
END

CHECK 4
BEGIN
  CONSIDER: whitespace, case, repeated merchant matching
END

CHECK 5
BEGIN
  CONSIDER: stable tests, predictable reports, code review
END
```

## 🔗 Resources

- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Features summarize facts inside a clear boundary.
- Review windows should be explicit and testable.
- Normalization improves matching without changing the original record.
- Deterministic grouping makes reports and tests reliable.
