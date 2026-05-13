# 01 - Fraud Signals, False Positives, And Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain fraud signals in plain language.
- Distinguish a suspicious flag from an accusation.
- Describe false positives, thresholds, and review queues.
- Validate a small fictional transaction record.
- Keep fraud examples local, educational, and privacy-aware.

## 🧠 Layman Explanation

A fraud signal is like a smoke alarm for transaction data. It can warn you that something deserves attention, but it does not prove there is a fire. A loud alarm should start a careful review, not a public accusation.

> Key mental model: a suspicious flag says "review this carefully," not "this person did something wrong."

This course uses fictional local data only. The examples teach validation, explainable rules, privacy, and testing. They do not connect to banks, score real people, make legal decisions, replace compliance teams, or create a regulated fraud-detection system.

## 🌍 Why This Matters

Finance and fintech teams often need to notice unusual transactions: a duplicate-looking charge, a sudden high amount, a merchant that looks unfamiliar, or repeated attempts in a short period. Professional systems must handle those signals carefully because mistakes can affect real people.

| Term | Plain Meaning | Professional Boundary |
|---|---|---|
| Signal | A clue in the data | Needs context before action |
| Flag | A record sent for review | Not proof of fraud |
| False positive | A harmless transaction that looks suspicious | Must be expected and reduced |
| Threshold | A rule limit, such as "amount over 500" | Must be documented and tested |
| Review queue | A list for humans or later checks | Should reveal only needed details |

## 📚 Concept Walkthrough

Suspicious-transaction tools usually combine small ideas:

| Question | Example | Python Habit |
|---|---|---|
| Is the row valid? | Does it have a date and decimal amount? | Validate before scoring |
| Is the value unusual? | Is the amount above a review limit? | Use explicit thresholds |
| Is the pattern unusual? | Are many transactions close together? | Group by account and date |
| Can reviewers understand it? | Why was it flagged? | Store reason codes |
| Can the report be shared safely? | Does it hide personal details? | Minimize output fields |

The first step is a reliable transaction model. If the input is messy, every later signal becomes weak.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import re

MONEY_PLACES = Decimal("0.01")
TRANSACTION_ID_RE = re.compile(r"^TXN-[0-9]{4}$")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


def parse_money(raw: str, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not include currency formatting")
    try:
        amount = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if amount <= Decimal("0.00"):
        raise ValueError(f"{field} must be positive")
    return amount


def parse_transaction_id(raw: str) -> str:
    clean = raw.strip().upper()
    if not TRANSACTION_ID_RE.fullmatch(clean):
        raise ValueError("transaction_id must look like TXN-0001")
    return clean


def build_transaction(
    transaction_id: str,
    account_id: str,
    occurred_on: str,
    merchant: str,
    amount: str,
    channel: str,
) -> Transaction:
    clean_account = account_id.strip().upper()
    if not clean_account.startswith("ACCT-"):
        raise ValueError("account_id must start with ACCT-")

    clean_merchant = " ".join(merchant.strip().split()).title()
    if len(clean_merchant) < 3:
        raise ValueError("merchant must be descriptive")

    clean_channel = channel.strip().lower()
    if clean_channel not in {"card", "transfer", "atm", "online"}:
        raise ValueError("channel must be card, transfer, atm, or online")

    return Transaction(
        transaction_id=parse_transaction_id(transaction_id),
        account_id=clean_account,
        occurred_on=date.fromisoformat(occurred_on),
        merchant=clean_merchant,
        amount=parse_money(amount, "amount"),
        channel=clean_channel,
    )


def high_amount_signal(transaction: Transaction, threshold: Decimal) -> str | None:
    if transaction.amount >= threshold:
        return f"review: amount {transaction.amount} is at or above {threshold}"
    return None


example = build_transaction(
    "txn-0001",
    "acct-demo-1",
    "2026-05-05",
    "fictional electronics shop",
    "845.25",
    "card",
)
print(example)
print(high_amount_signal(example, Decimal("500.00")))
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Calling a flag "fraud" | Overstates what the data proves | Say "needs review" |
| Using real customer records | Creates privacy and consent risk | Use fictional fixtures |
| Hiding thresholds | Reviewers cannot understand decisions | Store documented constants |
| Accepting invalid amounts | Bad inputs create false signals | Parse money from strings |
| Reporting full details everywhere | Exposes sensitive financial data | Minimize reports |

## 💡 Reminder

Fraud-signal work is careful review engineering: validate first, flag second, explain always.

## 🧼 Clean-Code Lens

- Keep transaction parsing separate from flagging.
- Use `Decimal` for money-like amounts.
- Store thresholds in named constants or configuration.
- Make signals explainable in plain language.
- Treat account IDs, merchants, dates, and amounts as sensitive.

## 🧪 Practice Tasks

1. Add a rejected example for an amount of `"0.00"`.
2. Add a threshold for ATM withdrawals above `300.00`.
3. Write a short note explaining why a high amount is not proof of fraud.
4. Add a new accepted channel named `wallet`.
5. List which fields should be hidden in a public demo report.

## ✅ Knowledge Check

1. What is the difference between a suspicious flag and an accusation?
2. Why should money-like values be parsed from strings with `Decimal`?
3. What false positive could happen with a high-amount rule?
4. Why should transaction data stay fictional in course exercises?
5. Which part of the example validates the channel boundary?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: review prompt, not proof, human context
END

CHECK 2
BEGIN
  CONSIDER: Decimal, exact decimal text, avoid binary float money errors
END

CHECK 3
BEGIN
  CONSIDER: legitimate purchase, travel, monthly bill, threshold context
END

CHECK 4
BEGIN
  CONSIDER: privacy, consent, financial sensitivity, local fixtures
END

CHECK 5
BEGIN
  CONSIDER: clean_channel, allowed set, ValueError
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [FTC Consumer Advice: How To Avoid a Scam](https://consumer.ftc.gov/articles/how-avoid-scam)

## 🧭 Takeaways

- Suspicious flags are review prompts, not conclusions.
- Validation protects every later signal.
- False positives are normal and must be handled respectfully.
- Financial reports should reveal only what reviewers need.
