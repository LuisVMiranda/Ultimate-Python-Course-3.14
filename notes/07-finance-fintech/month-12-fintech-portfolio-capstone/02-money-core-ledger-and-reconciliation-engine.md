# Money Core, Ledger, and Reconciliation Engine

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small money parser with explicit cent rounding.
- Load fictional ledger and statement records from local CSV-like rows.
- Reconcile references and amounts into clear review findings.
- Keep calculations separate from input/output code.

## 🧠 Layman Explanation

The engine is the part of the toolkit that does the careful thinking. It turns rows into typed records, checks the money, and compares what the ledger says against what the statement says.

Think of it like matching receipts to a bank statement. A mismatch does not automatically mean fraud or wrongdoing. It means a human should review the row.

> Key mental model: reconciliation code should produce explainable findings, not dramatic conclusions.

## 🌍 Why This Matters

Many finance bugs start with ordinary choices: parsing a number as `float`, ignoring a duplicate reference, rounding late, or treating missing rows as harmless. A capstone engine should model the opposite habit.

| Risk | Safer Habit |
|---|---|
| Binary float money drift | Parse from strings into `Decimal` |
| Silent bad rows | Validate required fields before calculation |
| Hidden rounding | Quantize at clear boundaries |
| Confusing mismatches | Use stable reason codes |
| Hard-to-test code | Keep pure functions separate from files and CLI |

## 📚 Concept Walkthrough

| Piece | Meaning | Practical Use |
|---|---|---|
| Money parser | Converts text to cents | Protects imports and tests |
| Ledger transaction | Internal record from the learner's ledger | Holds expected reference and amount |
| Statement line | External-like fictional row | Represents what the statement says |
| Finding | Review status | Explains missing or mismatched data |

The capstone should reject obviously invalid data early. It should also keep findings boring and precise: `amount_mismatch`, `missing_statement`, and `missing_ledger` are easier to test and review than vague messages.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENTS = Decimal("0.01")


@dataclass(frozen=True)
class LedgerTransaction:
    transaction_id: str
    reference: str
    amount: Decimal
    category: str


@dataclass(frozen=True)
class StatementLine:
    reference: str
    amount: Decimal


@dataclass(frozen=True)
class ReconciliationFinding:
    reference: str
    status: str
    ledger_amount: str | None = None
    statement_amount: str | None = None


def parse_money(raw_value: str) -> Decimal:
    try:
        value = Decimal(raw_value.strip())
    except (InvalidOperation, AttributeError) as error:
        raise ValueError(f"Invalid money value: {raw_value!r}") from error
    return value.quantize(CENTS, rounding=ROUND_HALF_UP)


def build_transaction(row: dict[str, str]) -> LedgerTransaction:
    required = ("transaction_id", "reference", "amount", "category")
    missing = [name for name in required if not row.get(name, "").strip()]
    if missing:
        raise ValueError(f"Missing ledger fields: {', '.join(missing)}")
    return LedgerTransaction(
        transaction_id=row["transaction_id"].strip(),
        reference=row["reference"].strip(),
        amount=parse_money(row["amount"]),
        category=row["category"].strip().lower(),
    )


def build_statement_line(row: dict[str, str]) -> StatementLine:
    if not row.get("reference", "").strip():
        raise ValueError("Statement reference is required")
    return StatementLine(reference=row["reference"].strip(), amount=parse_money(row["amount"]))


def reconcile(
    ledger: list[LedgerTransaction],
    statement: list[StatementLine],
) -> list[ReconciliationFinding]:
    ledger_by_reference = {item.reference: item for item in ledger}
    statement_by_reference = {item.reference: item for item in statement}
    findings: list[ReconciliationFinding] = []

    for transaction in ledger:
        statement_line = statement_by_reference.get(transaction.reference)
        if statement_line is None:
            findings.append(ReconciliationFinding(transaction.reference, "missing_statement", str(transaction.amount), None))
        elif transaction.amount != statement_line.amount:
            findings.append(
                ReconciliationFinding(
                    transaction.reference,
                    "amount_mismatch",
                    str(transaction.amount),
                    str(statement_line.amount),
                )
            )

    for statement_line in statement:
        if statement_line.reference not in ledger_by_reference:
            findings.append(ReconciliationFinding(statement_line.reference, "missing_ledger", None, str(statement_line.amount)))

    return sorted(findings, key=lambda finding: (finding.status, finding.reference))


if __name__ == "__main__":
    ledger_rows = [
        {"transaction_id": "tx-001", "reference": "invoice-100", "amount": "125.005", "category": "income"},
        {"transaction_id": "tx-002", "reference": "fee-200", "amount": "-2.50", "category": "fees"},
    ]
    statement_rows = [
        {"reference": "invoice-100", "amount": "125.01"},
        {"reference": "external-999", "amount": "-9.00"},
    ]
    ledger = [build_transaction(row) for row in ledger_rows]
    statement = [build_statement_line(row) for row in statement_rows]
    print(reconcile(ledger, statement))
```

This example uses in-memory rows so the logic stays easy to test. A later CLI can read CSV files and pass dictionaries into these functions.

## ⚠️ Common Mistakes

- Creating `Decimal` values from floats instead of strings.
- Rounding only when printing, after incorrect values already moved through the program.
- Letting duplicate references silently overwrite earlier records.
- Returning human paragraphs where stable status codes would be easier to test.
- Treating `amount_mismatch` as proof of misconduct.

## 💡 Reminder

Money code should make every conversion and rounding rule visible.

## 🧼 Clean-Code Lens

- Keep parsing, validation, reconciliation, and rendering separate.
- Use immutable dataclasses for records that should not change during review.
- Use stable status strings for reports and tests.
- Raise clear exceptions for malformed input.
- Keep examples local and fictional.

## 🧪 Practice Tasks

1. Add a duplicate-reference check before reconciliation.
2. Add a `currency` field and reject mixed currencies.
3. Add a finding status for references that appear twice in the statement.
4. Write a test for an invalid amount such as `"12.3x"`.
5. Explain where file reading should live in the final toolkit.

## ✅ Knowledge Check

1. Why does `parse_money()` accept a string instead of a float?
2. Why does the example quantize values before reconciliation?
3. What is the difference between `missing_statement` and `missing_ledger`?
4. Why are stable status strings useful?
5. Why should file reading be kept outside the core reconciliation function?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: exact decimal input, float drift, imported text
END

QUESTION 2
BEGIN
  CONSIDER: cent boundary, consistent comparison, explicit rounding
END

QUESTION 3
BEGIN
  COMPARE: ledger-only reference, statement-only reference
END

QUESTION 4
BEGIN
  CONSIDER: tests, reports, review queues, predictable output
END

QUESTION 5
BEGIN
  CONSIDER: pure logic, testability, CLI separation
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Reconciliation starts with trustworthy money parsing.
- Findings should be precise review prompts, not accusations.
- Small pure functions make finance behavior easier to test and explain.
