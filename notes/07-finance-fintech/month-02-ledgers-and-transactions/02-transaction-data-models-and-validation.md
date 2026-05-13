# Transaction Data Models And Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model a transaction with a `dataclass`.
- Validate dates, transaction types, categories, and money signs.
- Keep validation errors readable for beginners and reviewers.
- Reject ambiguous financial records before they enter the ledger.
- Write deterministic tests for transaction rules.

## 🧠 Layman Explanation

A transaction model is like a form with strict rules. It says, "This is what a valid money event must contain." Validation is the person at the door checking whether the form is complete before it gets filed.

> Key mental model: validation is cheaper at the doorway than after a report is wrong.

When a program accepts financial records, the safest default is to reject unclear records early. That does not mean being harsh to users; it means giving clear error messages before bad data becomes trusted data.

## 🌍 Why This Matters

Finance and fintech teams care about auditability. If a transaction is missing a date, has a confusing sign, or includes a free-form category that later code does not understand, the problem may only appear after monthly reports, reconciliations, or compliance checks are already wrong.

| Rule | Why It Exists | Example Failure |
|---|---|---|
| Date must parse | Reports need reliable periods | `"next Friday"` cannot sort safely. |
| Type must be allowlisted | Direction must be predictable | `"misc"` gives no sign rule. |
| Amount must match type | Balances must be correct | Expense stored as `20.00`. |
| Category must be present | Reports need grouping | Blank category hides spending. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| `dataclass` | Class built for storing fields | Transaction records with readable attributes |
| Allowlist | Accepted values only | `income`, `expense`, `transfer`, `correction` |
| Invariant | Rule that must always hold | Expenses are negative |
| Validation error | Clear rejection message | `"expense amount must be negative"` |

## 💻 Code Example

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import unittest

MONEY_PLACES = Decimal("0.01")
VALID_TYPES = {"income", "expense", "transfer", "correction"}


def parse_money(raw: str) -> Decimal:
    try:
        value = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid money value: {raw!r}") from exc
    return value


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    transaction_type: str
    category: str
    description: str
    amount: Decimal

    def validate(self) -> None:
        if not self.transaction_id.strip():
            raise ValueError("transaction_id is required")
        if self.transaction_type not in VALID_TYPES:
            raise ValueError("transaction_type is not recognized")
        if not self.category.strip():
            raise ValueError("category is required")
        if self.transaction_type == "income" and self.amount <= Decimal("0.00"):
            raise ValueError("income amount must be positive")
        if self.transaction_type == "expense" and self.amount >= Decimal("0.00"):
            raise ValueError("expense amount must be negative")


class TransactionValidationTests(unittest.TestCase):
    def test_rejects_positive_expense(self) -> None:
        item = Transaction(
            transaction_id="tx-001",
            posted_on=date.fromisoformat("2026-05-02"),
            transaction_type="expense",
            category="food",
            description="Groceries",
            amount=parse_money("20.00"),
        )

        with self.assertRaisesRegex(ValueError, "expense amount"):
            item.validate()


if __name__ == "__main__":
    unittest.main()
```

The model is intentionally small. It does not try to know every accounting rule in the world. It protects the beginner ledger rules that this month depends on.

## ⚠️ Common Mistakes

- Validating only in the CLI and leaving the data model unprotected.
- Using broad transaction types that later code cannot interpret.
- Raising errors such as `"bad data"` instead of telling the learner what failed.
- Allowing blank descriptions and categories in examples meant to teach auditability.
- Parsing money after arithmetic has already happened.

## 💡 Reminder

Good validation makes invalid states hard to store and easy to explain.

## 🧼 Clean-Code Lens

- Put validation close to the data it protects.
- Keep allowlists as named constants.
- Prefer `date.fromisoformat()` for clear ISO date examples.
- Keep test fixtures small enough to read in one screen.

## 🧪 Practice Tasks

1. Add a rule that `description` must contain at least three non-space characters.
2. Add a `transfer` example and decide whether zero should be allowed.
3. Write a test that rejects an unknown transaction type.
4. Change the error message for blank categories so it names the field exactly.

## ✅ Knowledge Check

1. What does `@dataclass(frozen=True)` communicate to a reader?
2. Why should transaction types come from an allowlist?
3. What is an invariant in the transaction model?
4. Why is a precise validation error better than a generic one?
5. Which input should be converted to `Decimal`: a string or a float?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: field container, immutable intent, safer records
END

CHECK 2
BEGIN
  CONSIDER: known rules, predictable signs, reporting groups
END

CHECK 3
BEGIN
  CONSIDER: rule always true, income positive, expense negative
END

CHECK 4
BEGIN
  CONSIDER: fix speed, learner feedback, audit review
END

CHECK 5
BEGIN
  CONSIDER: string input, Decimal exactness, avoid float construction
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- A transaction model protects the ledger from ambiguous records.
- Validation rules should match the reporting rules learners will use later.
- Tests should prove that invalid money signs are rejected.
- Clear error messages are part of professional finance tooling.
