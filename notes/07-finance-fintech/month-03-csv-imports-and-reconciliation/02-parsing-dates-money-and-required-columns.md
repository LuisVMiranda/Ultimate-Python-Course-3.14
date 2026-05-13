# 02 - Parsing Dates, Money, and Required Columns

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Parse statement dates with `datetime.date`.
- Parse money-like values with `Decimal`.
- Validate required CSV columns and row values.
- Represent imported rows with a frozen `dataclass`.
- Write beginner-friendly errors for invalid statement rows.

## 🧠 Layman Explanation

Reading a CSV row as text is only the first step. A finance program needs to ask, "Is this date real? Is this money exact? Does this row have enough information to compare later?"

> Key mental model: parsing turns raw text into trusted program values, but only after validation succeeds.

The program should reject suspicious rows before they enter the ledger or reconciliation process.

## 🌍 Why This Matters

Financial files often move between tools. One export may use `2026-05-02`; another may use `05/02/2026`. One row may contain `$82.45`; another may contain `82.45`. A professional tool must define what it accepts instead of guessing silently.

| Field | Accepted Here | Rejected Here |
|---|---|---|
| `posted_on` | ISO date like `2026-05-02` | Blank or impossible dates |
| `amount` | Decimal text like `-82.45` | Floats, currency symbols, words |
| `description` | Nonblank text | Empty strings |
| `reference` | Nonblank import reference | Missing duplicate-prone rows |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| `Decimal` | Exact decimal arithmetic type | Preserve cents accurately |
| Quantizing | Rounding or enforcing decimal places | Keep money at two places |
| ISO date | `YYYY-MM-DD` date text | Sort and compare dates reliably |
| Frozen dataclass | Record object that should not change after creation | Preserve imported row facts |

## 💻 Code Example

```python
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO

MONEY_PLACES = Decimal("0.01")
REQUIRED_COLUMNS = {"posted_on", "description", "amount", "reference"}


def parse_money(raw: str) -> Decimal:
    cleaned = raw.strip()
    if "$" in cleaned or "," in cleaned:
        raise ValueError("amount must be plain decimal text without symbols")
    try:
        return Decimal(cleaned).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid amount: {raw!r}") from exc


@dataclass(frozen=True)
class StatementRow:
    line_number: int
    posted_on: date
    description: str
    amount: Decimal
    reference: str


def parse_statement(csv_text: str) -> list[StatementRow]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("statement CSV must include headers")
    missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")

    parsed: list[StatementRow] = []
    for line_number, row in enumerate(reader, start=2):
        try:
            posted_on = date.fromisoformat((row["posted_on"] or "").strip())
            description = (row["description"] or "").strip()
            reference = (row["reference"] or "").strip()
            amount = parse_money(row["amount"] or "")
        except ValueError as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc

        if not description:
            raise ValueError(f"line {line_number}: description is required")
        if not reference:
            raise ValueError(f"line {line_number}: reference is required")
        parsed.append(StatementRow(line_number, posted_on, description, amount, reference))
    return parsed


sample = """posted_on,description,amount,reference
2026-05-02,Fictional grocery shop,-82.45,stmt-100
"""

if __name__ == "__main__":
    print(parse_statement(sample)[0])
```

The parser is intentionally strict. If a bank-like export changes format later, the program should ask for a mapping step instead of making hidden assumptions.

## ⚠️ Common Mistakes

- Converting money with `float`.
- Accepting dates in several formats without documenting which one won.
- Allowing blank references that make duplicate detection weaker.
- Quantizing after many calculations instead of at the import boundary and final report.
- Hiding row-level parsing errors behind a generic "bad file" message.

## 💡 Reminder

Use `Decimal` from strings, not from floats. Exact input is the foundation of trustworthy money-like calculations.

## 🧼 Clean-Code Lens

- Put money parsing in one small function.
- Use a record type for parsed rows.
- Keep raw parsing errors close to row numbers.
- Reject ambiguous symbols instead of guessing.
- Make date format expectations visible in examples and docs.

## 🧪 Practice Tasks

1. Add a `currency` column and only accept `USD` for this fictional exercise.
2. Reject zero-amount statement rows unless the lesson explicitly allows them.
3. Add a test for `2026-02-30`.
4. Add a test for `$10.00` and explain why it is rejected here.
5. Write a short note describing how a real system might use an import mapping layer.

## ✅ Knowledge Check

1. Why should money be parsed from strings into `Decimal`?
2. What does `date.fromisoformat()` protect against?
3. Why does the parser require a reference field?
4. Why might rejecting `$10.00` be safer than stripping the dollar sign silently?
5. What makes a frozen dataclass useful for imported rows?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: exact decimal input, cents, no binary float
END

CHECK 2
BEGIN
  CONSIDER: real calendar date, sortable format, validation
END

CHECK 3
BEGIN
  CONSIDER: duplicate detection, traceability, matching
END

CHECK 4
BEGIN
  CONSIDER: explicit format, import contract, no hidden cleanup
END

CHECK 5
BEGIN
  CONSIDER: immutable facts, audit trail, stable comparisons
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)

## 🧭 Takeaways

- Parsing is a trust boundary, not a formatting chore.
- Dates, amounts, descriptions, and references need explicit validation.
- `Decimal` and ISO dates keep beginner finance examples precise.
- Clear row errors are part of good user experience.
