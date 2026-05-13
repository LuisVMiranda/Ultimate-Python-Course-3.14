# Ledger Mental Models And Transaction Signs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a ledger in plain language.
- Separate transaction type from transaction amount.
- Use explicit signs for income and expenses.
- Identify why vague financial records cause bugs.
- Build a small balance summary with `Decimal`.

## 🧠 Layman Explanation

A ledger is a careful notebook of money events. It does not only say "coffee, 4.50"; it says when the event happened, whether money came in or went out, what category it belongs to, and enough detail to explain the balance later.

> Key mental model: a ledger is not a pile of numbers; it is a timeline of accountable money events.

In finance code, a number without direction is dangerous. `50.00` could mean salary income, a grocery expense, a refund, or a correction. Professional systems make that direction explicit so humans and programs do not guess.

## 🌍 Why This Matters

Ledger thinking appears in budgeting apps, accounting tools, bank import pipelines, reconciliation scripts, billing systems, and audit reports. Even when a real fintech system is much more complex, the beginner habit is the same: preserve meaning before calculating totals.

| Field | Plain Meaning | Professional Risk If Missing |
|---|---|---|
| Date | When the event belongs in the timeline | Reports can land in the wrong month. |
| Type | Income, expense, transfer, correction | Balances can be reversed. |
| Amount | Money value stored exactly | Floating-point drift can change totals. |
| Category | Business meaning | Reports become hard to review. |
| Note | Human explanation | Audits become guesswork. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Ledger | Ordered collection of money events | Personal finance tracker, business journal, bank import review |
| Transaction | One recorded money event | Paycheck, grocery purchase, refund, fee |
| Sign convention | Rule for positive and negative values | Income positive, expense negative |
| Balance invariant | Rule that must stay true | Starting balance plus transactions equals ending balance |

## 💻 Code Example

This example keeps the sign convention simple: income is positive, expense is negative. It stores fictional transactions only.

```python
from decimal import Decimal

MONEY_PLACES = Decimal("0.01")


def money(value: str) -> Decimal:
    return Decimal(value).quantize(MONEY_PLACES)


transactions = [
    {"date": "2026-05-01", "type": "income", "description": "Fictional paycheck", "amount": money("1200.00")},
    {"date": "2026-05-02", "type": "expense", "description": "Groceries", "amount": money("-83.45")},
    {"date": "2026-05-03", "type": "expense", "description": "Transit pass", "amount": money("-35.00")},
]

balance = sum((item["amount"] for item in transactions), Decimal("0.00"))

print(f"Ledger balance: {balance.quantize(MONEY_PLACES)}")
```

The code uses `Decimal` from strings because financial learners should avoid `Decimal(1.23)` and `float` money calculations. The sign is already part of the stored amount, so the balance calculation does not need hidden logic.

## ⚠️ Common Mistakes

- Storing expenses as positive numbers and hoping later code remembers to subtract them.
- Using `float` because it looks shorter than `Decimal`.
- Dropping dates or descriptions during cleanup.
- Mixing transaction direction into category names, such as `"negative-food"`.
- Treating a ledger as a final report instead of an auditable source of truth.

## 💡 Reminder

Make the sign convention boring, explicit, and consistent before you build reports.

## 🧼 Clean-Code Lens

- Use one parser for money strings.
- Keep transaction direction visible in the data model.
- Separate validation from reporting.
- Use names such as `income_total`, `expense_total`, and `net_balance` instead of vague names such as `total`.

## 🧪 Practice Tasks

1. Write three fictional transactions for one week using income as positive and expenses as negative.
2. Add a `category` field to each transaction.
3. Calculate income total, expense total, and net balance separately.
4. Explain what would break if an expense accidentally used a positive amount.

## ✅ Knowledge Check

1. What is the difference between a ledger and a balance?
2. Why should financial examples avoid `float` for money-like values?
3. If expenses are stored as negative values, what should an income value look like?
4. Which fields help a reviewer understand why a transaction exists?
5. What is one risk of hiding sign rules inside report code?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: source events, computed result
END

CHECK 2
BEGIN
  CONSIDER: binary representation, exact decimal strings, accounting invariants
END

CHECK 3
BEGIN
  CONSIDER: positive Decimal, explicit convention
END

CHECK 4
BEGIN
  CONSIDER: date, type, amount, category, note, source
END

CHECK 5
BEGIN
  CONSIDER: guessing, duplicate logic, reversed totals
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 built-in types documentation](https://docs.python.org/3.14/library/stdtypes.html)
- [CFPB budgeting guide](https://www.consumerfinance.gov/about-us/blog/budgeting-how-to-create-a-budget-and-stick-with-it/)

## 🧭 Takeaways

- A ledger records accountable events, not just totals.
- Signs must follow one consistent rule.
- `Decimal` values should come from strings in beginner finance code.
- Good transaction records make later reports easier to trust.
