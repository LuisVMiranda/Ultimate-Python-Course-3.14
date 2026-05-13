# Balances, Categories, And Running Totals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Calculate a ledger balance from transaction amounts.
- Group spending and income by category.
- Build a running balance timeline.
- Explain why totals must be traceable back to transactions.
- Avoid report code that mutates source records.

## 🧠 Layman Explanation

A balance is the result of walking through the ledger and adding each money event. A category summary is the same walk with labels, like "food," "rent," or "income."

> Key mental model: every report number should be able to point back to the transactions that created it.

Running totals are useful because they show the story over time. If a final balance is surprising, the running balance helps you find the transaction where the story changed.

## 🌍 Why This Matters

Professional finance tools rarely stop at one total. They need category summaries, monthly totals, cash-flow views, and audit trails. The same beginner rules apply: keep calculations deterministic, avoid hidden mutation, and preserve enough detail for a reviewer.

| Report | Question It Answers | Risk To Watch |
|---|---|---|
| Net balance | What is the total movement? | Reversed signs hide losses. |
| Category totals | Where did money go or come from? | Missing categories weaken reports. |
| Running balance | How did the balance change over time? | Incorrect ordering causes false history. |
| Transaction count | How much data produced the report? | Empty reports can look valid. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Aggregation | Combining many records into a summary | Total spending by category |
| Running total | Balance after each transaction | Account timeline review |
| Sort key | Field used to order records | Date plus transaction ID |
| Traceability | Ability to explain a number | Audit and debugging support |

## 💻 Code Example

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from collections import defaultdict

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    category: str
    amount: Decimal


def summarize_by_category(transactions: list[Transaction]) -> dict[str, Decimal]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for item in transactions:
        totals[item.category] += item.amount
    return {key: value.quantize(MONEY_PLACES) for key, value in sorted(totals.items())}


def running_balances(transactions: list[Transaction]) -> list[tuple[str, Decimal]]:
    balance = Decimal("0.00")
    rows: list[tuple[str, Decimal]] = []
    ordered = sorted(transactions, key=lambda item: (item.posted_on, item.transaction_id))

    for item in ordered:
        balance += item.amount
        rows.append((item.transaction_id, balance.quantize(MONEY_PLACES)))

    return rows


sample = [
    Transaction("tx-002", date.fromisoformat("2026-05-02"), "food", Decimal("-21.35")),
    Transaction("tx-001", date.fromisoformat("2026-05-01"), "income", Decimal("400.00")),
    Transaction("tx-003", date.fromisoformat("2026-05-03"), "transport", Decimal("-12.00")),
]

print(summarize_by_category(sample))
print(running_balances(sample))
```

The functions return new summary objects. They do not edit the source transactions, which keeps the ledger as the trusted record.

## ⚠️ Common Mistakes

- Sorting only by date when multiple transactions happen on the same date.
- Mutating transaction amounts while preparing a report.
- Combining income and expenses into one category without explaining the signs.
- Displaying a balance without a transaction count.
- Forgetting to quantize final money values for presentation.

## 💡 Reminder

Reports should be reproducible: the same ledger input should produce the same totals every time.

## 🧼 Clean-Code Lens

- Keep pure summary functions separate from file reading and CLI printing.
- Use stable sort keys such as `(posted_on, transaction_id)`.
- Return data structures first, then format them for humans later.
- Include transaction counts in reports so empty inputs are visible.

## 🧪 Practice Tasks

1. Add a function that returns the largest expense by absolute amount.
2. Add a monthly summary using the first seven characters of an ISO date.
3. Include transaction count beside each category total.
4. Write down how you would investigate a wrong running balance.

## ✅ Knowledge Check

1. Why should running balances use a stable sort order?
2. What does category aggregation help a user understand?
3. Why should report functions avoid mutating source transactions?
4. What is one reason to show transaction count beside a total?
5. Why should every report number be traceable?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: same date, transaction_id, deterministic history
END

CHECK 2
BEGIN
  CONSIDER: spending pattern, income source, budget review
END

CHECK 3
BEGIN
  CONSIDER: source of truth, reproducibility, audit trail
END

CHECK 4
BEGIN
  CONSIDER: empty data, small sample, confidence
END

CHECK 5
BEGIN
  CONSIDER: debugging, review, trust, financial correctness
END
```

## 🔗 Resources

- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 sorting HOWTO](https://docs.python.org/3.14/howto/sorting.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Balances are calculated from transaction history.
- Category totals need clear sign rules.
- Running totals help explain how the final balance happened.
- Report code should preserve the ledger instead of rewriting it.
