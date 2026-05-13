# 03 - Explainable Rule Engine And Reason Codes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why suspicious-transaction rules need reason codes.
- Build small deterministic rules instead of one tangled condition.
- Assign severity without making accusations.
- Combine transaction-level and daily-feature rules.
- Keep thresholds documented and easy to test.

## 🧠 Layman Explanation

An explainable rule engine is a checklist. Each rule looks for one specific condition and writes down why it raised its hand. A reviewer should never have to guess why a transaction appeared in the queue.

> Key mental model: every flag needs a reason that a reviewer can read, challenge, and test.

Rules are not magic. They are written by people, tested by people, and limited by the data they see.

## 🌍 Why This Matters

Financial tools can cause harm when decisions are opaque. Even in an educational project, you should practice traceability: the output should say which rule fired, what threshold was used, and why the finding is only a review signal.

| Rule Quality | Weak Version | Better Version |
|---|---|---|
| Name | `bad_txn` | `HIGH_AMOUNT_REVIEW` |
| Explanation | "Suspicious" | "Amount is at or above review threshold" |
| Threshold | Hidden number | Named constant |
| Severity | Emotional wording | Low, medium, high |
| Output | Raw customer details | Minimized review fields |

## 📚 Concept Walkthrough

The example below uses two layers:

| Layer | Responsibility |
|---|---|
| Transaction rule | Inspect one transaction at a time |
| Daily feature rule | Inspect an account-day summary |
| Flag object | Store a stable reason code and severity |
| Rule runner | Collect outputs without mutating inputs |

Small rules are easier to test and safer to adjust.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

HIGH_AMOUNT_THRESHOLD = Decimal("750.00")
DAILY_COUNT_THRESHOLD = 4
DAILY_TOTAL_THRESHOLD = Decimal("1200.00")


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


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


def high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="HIGH_AMOUNT_REVIEW",
        severity="medium",
        explanation=f"Amount {transaction.amount} is at or above {HIGH_AMOUNT_THRESHOLD}.",
    )


def online_high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.channel != "online" or transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="ONLINE_HIGH_AMOUNT_REVIEW",
        severity="high",
        explanation="Online transaction also meets the high-amount review threshold.",
    )


def daily_velocity_rule(features: DailyFeatures) -> ReviewFlag | None:
    if features.transaction_count < DAILY_COUNT_THRESHOLD and features.total_amount < DAILY_TOTAL_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=f"{features.account_id}:{features.occurred_on.isoformat()}",
        account_id=features.account_id,
        reason_code="DAILY_VELOCITY_REVIEW",
        severity="medium",
        explanation=(
            f"{features.transaction_count} transactions totaling {features.total_amount} "
            f"on {features.occurred_on.isoformat()}."
        ),
    )


def run_transaction_rules(transactions: list[Transaction]) -> list[ReviewFlag]:
    rules = [high_amount_rule, online_high_amount_rule]
    flags: list[ReviewFlag] = []
    for transaction in transactions:
        for rule in rules:
            flag = rule(transaction)
            if flag is not None:
                flags.append(flag)
    return flags


transactions = [
    Transaction("TXN-0001", "ACCT-1", date(2026, 5, 5), "Fictional Cafe", Decimal("18.25"), "card"),
    Transaction("TXN-0002", "ACCT-1", date(2026, 5, 5), "Fictional Electronics", Decimal("845.00"), "online"),
]
features = DailyFeatures(
    "ACCT-1",
    date(2026, 5, 5),
    transaction_count=5,
    total_amount=Decimal("1300.00"),
    largest_amount=Decimal("845.00"),
    merchants=("FICTIONAL CAFE", "FICTIONAL ELECTRONICS"),
    channels=("card", "online"),
)

for flag in [*run_transaction_rules(transactions), daily_velocity_rule(features)]:
    if flag is not None:
        print(flag)
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| One giant `if` statement | Hard to explain and test | One rule per concept |
| Vague reason codes | Reviewers cannot triage | Stable names like `HIGH_AMOUNT_REVIEW` |
| Accusatory severity | Can mislead users | Low, medium, high review priority |
| Hidden thresholds | Rules become arbitrary | Named constants |
| Ignoring duplicate flags | Queues become noisy | Report reason codes clearly |

## 💡 Reminder

If a reviewer cannot explain why a flag exists, the rule is not ready.

## 🧼 Clean-Code Lens

- Keep each rule as a pure function.
- Return `None` when a rule does not fire.
- Use immutable flag records.
- Keep reason codes stable for tests and reports.
- Separate transaction rules from window-level rules.

## 🧪 Practice Tasks

1. Add a low-severity rule for three same-merchant purchases in a day.
2. Change the high-amount threshold and explain which tests should change.
3. Add a rule name to each rule function in a small table.
4. Write a paragraph explaining why severity is not guilt.
5. Add a deterministic sort key for flags before reporting.

## ✅ Knowledge Check

1. Why do suspicious-transaction tools need reason codes?
2. What does a pure rule function make easier?
3. Why should thresholds be named constants?
4. What false positive could come from `ONLINE_HIGH_AMOUNT_REVIEW`?
5. Why is `severity="high"` still not an accusation?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: explainability, auditability, testing, reviewer trust
END

CHECK 2
BEGIN
  CONSIDER: deterministic input/output, unit tests, no hidden state
END

CHECK 3
BEGIN
  CONSIDER: documentation, review, easy adjustment, readable tests
END

CHECK 4
BEGIN
  CONSIDER: legitimate purchase, known merchant, travel, one-time expense
END

CHECK 5
BEGIN
  CONSIDER: priority only, review needed, no proof, no legal conclusion
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [FTC Consumer Advice: How To Avoid a Scam](https://consumer.ftc.gov/articles/how-avoid-scam)

## 🧭 Takeaways

- Explainable rules are easier to test and review.
- Reason codes should be stable, plain, and non-accusatory.
- Severity means queue priority, not proof.
- Small pure functions keep fraud-signal logic maintainable.
