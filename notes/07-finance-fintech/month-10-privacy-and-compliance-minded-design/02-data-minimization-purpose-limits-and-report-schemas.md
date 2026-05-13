# Data Minimization, Purpose Limits, and Report Schemas

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data minimization in everyday language.
- Design a purpose-limited report schema.
- Remove fields that are not needed for the approved report purpose.
- Validate records before writing a minimized finance report.

## 🧠 Layman Explanation

Data minimization means "do not carry the whole filing cabinet when one page is enough."

If a report only needs monthly totals by category, it probably does not need customer names, full account numbers, emails, raw transaction descriptions, or internal reviewer notes.

> Key mental model: a report should contain the smallest useful version of the data.

## 🌍 Why This Matters

Many privacy failures are not caused by advanced attackers. They happen because teams create broad exports, attach unnecessary spreadsheets, or keep copies that no one can justify later.

In a professional finance workflow, the report schema should match the approved purpose:

| Purpose | Needed Fields | Fields To Challenge |
|---|---|---|
| Monthly category totals | month, category, total amount, currency | name, email, account id |
| Reconciliation exception queue | transaction id, amount, reason code | full account number, private notes |
| Portfolio summary | asset class, value, allocation percent | owner name, tax id |
| Fraud review prompt | transaction id, reason code, masked account | accusation labels, full identity |

## 📚 Concept Walkthrough

| Concept | Meaning | Design Habit |
|---|---|---|
| Purpose limit | Data is used only for a stated reason | Put the purpose in config or report metadata |
| Export schema | The fields allowed to leave a boundary | Keep an allowlist, not a blocklist |
| Derived total | A computed summary that may reduce exposure | Export category totals instead of raw rows |
| Need-to-know | Only include data needed for the task | Challenge every identifier |

## 💻 Code Example

This example uses an allowlist. The report only keeps fields approved for a monthly category summary.

```python
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from io import StringIO


APPROVED_MONTHLY_SUMMARY_FIELDS = ("month", "category", "amount", "currency")


def parse_amount(raw_value: str) -> Decimal:
    try:
        amount = Decimal(raw_value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid amount: {raw_value!r}") from exc
    if amount < Decimal("0"):
        raise ValueError("amount must be non-negative for this summary")
    return amount


def minimize_record(record: dict[str, str], allowed_fields: tuple[str, ...]) -> dict[str, str]:
    missing = [field for field in allowed_fields if not record.get(field, "").strip()]
    if missing:
        raise ValueError(f"record is missing required fields: {', '.join(missing)}")
    return {field: record[field].strip() for field in allowed_fields}


def build_monthly_summary_rows(csv_text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(csv_text))
    minimized_rows: list[dict[str, str]] = []

    for row_number, row in enumerate(reader, start=2):
        minimized = minimize_record(row, APPROVED_MONTHLY_SUMMARY_FIELDS)
        parse_amount(minimized["amount"])
        minimized_rows.append(minimized)

    return minimized_rows


if __name__ == "__main__":
    sample = """customer_name,account_id,month,category,amount,currency,private_note
Mina Park,ACCT-100,2026-04,Groceries,82.14,USD,do not export
Mina Park,ACCT-100,2026-04,Transport,25.00,USD,do not export
"""
    print(build_monthly_summary_rows(sample))
```

Notice that the sample input contains sensitive fields, but the output does not carry them forward.

## ⚠️ Common Mistakes

- Using a blocklist like "remove `password`" instead of an allowlist of approved fields.
- Exporting raw notes when only a reason code is needed.
- Keeping account IDs because they are convenient for debugging.
- Forgetting that derived reports can still reveal behavior.
- Allowing blank amount, month, or category fields into financial summaries.

## 💡 Reminder

An allowlist is usually safer than a blocklist because it starts from "export nothing unless approved."

## 🧼 Clean-Code Lens

- Put allowed fields in a named constant or policy file.
- Validate required fields before generating reports.
- Use `Decimal`, not `float`, for money-like values.
- Keep raw input parsing separate from minimized report creation.
- Include the report purpose in generated metadata.

## 🧪 Practice Tasks

1. Add a `purpose` string to the output metadata.
2. Reject rows where `currency` is not `USD`, `EUR`, or `BRL`.
3. Change the allowed fields for a reconciliation exception report.
4. Explain why `private_note` should not appear in a monthly summary.

## ✅ Knowledge Check

1. What does data minimization mean in finance reporting?
2. Why is an allowlist safer than a blocklist for exports?
3. Why should `Decimal` be used for money-like values?
4. What fields are needed for a monthly category summary?
5. Why can derived reports still expose private behavior?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: metadata dictionary
  INCLUDE: purpose, generated_by, allowed_fields
END

TASK 2
BEGIN
  DEFINE: allowed currencies set
  IF currency not in set
  RAISE: validation error
END

TASK 3
BEGIN
  CHOOSE: transaction_id, amount, currency, reason_code
  EXCLUDE: name, email, full account id
END

TASK 4
BEGIN
  CONSIDER: private notes, unnecessary details, exposure
  WATCH: debugging convenience
END
```

## 🔗 Resources

- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Data minimization turns privacy into a concrete schema decision.
- Purpose-limited reports should export only fields needed for that purpose.
- Validation protects both correctness and privacy.
- Convenient debugging fields are often risky export fields.
