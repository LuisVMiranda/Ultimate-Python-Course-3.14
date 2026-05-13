# Concat, Stacking, And Monthly Files

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pd.concat` to stack same-shaped tables.
- Add source labels when combining monthly files.
- Check schema consistency before concatenation.
- Explain when concatenation is different from a join.
- Avoid mixing private raw exports into public report tables.

## 🧠 Layman Explanation

If a join is matching two different notebooks by a shared ID, concatenation is placing pages from the same kind of notebook into one larger notebook. January orders and February orders have the same columns, so you can stack them.

> Key mental model: concatenate rows when tables have the same meaning; join columns when tables describe different parts of the same event.

## 🌍 Why This Matters

Analysts often receive one file per month, one file per region, or one export per department. Before building a quarterly report, those repeated files must become one consistent table. If one file has a missing column, different date format, or extra private field, the combined report can become misleading.

Professional workflows attach source information so a suspicious row can be traced back to the file or reporting period that produced it.

## 📚 Concept Walkthrough

| Operation | Plain Meaning | Example |
|---|---|---|
| Concatenate rows | Stack same-shaped records | January orders plus February orders |
| Concatenate columns | Place columns side by side by index | Rare in beginner reporting, risky if indexes differ |
| Join | Match different tables by key | Orders plus customer regions |
| Source label | Track where rows came from | `source_month = "2026-01"` |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


JANUARY = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C002,89.99
"""

FEBRUARY = """order_id,customer_id,order_total
O2001,C001,35.50
O2002,C003,64.25
"""

REQUIRED_COLUMNS = ["order_id", "customer_id", "order_total"]


def read_month(csv_text: str, source_month: str) -> pd.DataFrame:
    frame = pd.read_csv(StringIO(csv_text), dtype=str)
    missing = set(REQUIRED_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(f"{source_month} missing columns: {sorted(missing)}")
    output = frame.loc[:, REQUIRED_COLUMNS].copy()
    output["source_month"] = source_month
    return output


def stack_months(months: list[pd.DataFrame]) -> pd.DataFrame:
    stacked = pd.concat(months, ignore_index=True)
    stacked["order_total"] = pd.to_numeric(stacked["order_total"], errors="raise")
    return stacked


orders = stack_months([
    read_month(JANUARY, "2026-01"),
    read_month(FEBRUARY, "2026-02"),
])

print(orders)
print(orders.groupby("source_month", as_index=False)["order_total"].sum())
```

The `source_month` column is small but important. It lets you trace totals back to the input period, test monthly completeness, and explain differences when a stakeholder asks why a number changed.

## 🧾 Concatenation Safety Checks

| Check | Why It Matters | Example Tool |
|---|---|---|
| Required columns | Prevents missing fields from becoming `NaN` silently | `set(...).difference(...)` |
| Column order | Keeps exports predictable | `frame.loc[:, REQUIRED_COLUMNS]` |
| Source label | Preserves traceability | `source_month` |
| Type conversion | Prevents text totals from sorting like words | `pd.to_numeric` |
| Duplicate IDs | Reveals repeated imports | `.duplicated()` |

## ⚠️ Common Mistakes

- Concatenating files with different schemas without noticing.
- Forgetting `ignore_index=True` and keeping repeated source indexes.
- Treating concatenation as a way to attach customer details.
- Losing the month or file name that explains where rows came from.
- Including raw private columns in a stacked table that will become public.

## 💡 Reminder

Stack repeated records only after proving the files have the same expected shape.

## 🧼 Clean-Code Lens

- Use one loader function for each repeated file type.
- Add a source label inside the loader, not later by memory.
- Normalize column order before concatenating.
- Convert numbers once, after all rows are stacked.
- Keep raw files separate from public report tables.

## 🧪 Practice Tasks

1. Add a March CSV string and include it in the stack.
2. Add a missing `order_total` column to one month and explain the error.
3. Add a duplicate `order_id` across months and count it after concatenation.
4. Group totals by `source_month` and count orders per month.
5. Explain why customer email should not be part of the monthly orders stack.

## ✅ Knowledge Check

1. How is concatenation different from a join?
2. Why should a source label be added before stacking files?
3. What does `ignore_index=True` protect against?
4. Why should schemas be checked before `pd.concat`?
5. When would a duplicate order ID across monthly files be suspicious?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: read_month, source_month, list of frames
END

TASK 2
BEGIN
  CONSIDER: required columns, ValueError, source label
END

TASK 3
BEGIN
  CONSIDER: duplicated, subset order_id, import replay
END

TASK 4
BEGIN
  CONSIDER: groupby, source_month, sum, count
END

TASK 5
BEGIN
  CONSIDER: least data, private field, public output
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `list` documentation](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pandas User Guide: Merge, join, concatenate and compare](https://pandas.pydata.org/pandas-docs/stable/user_guide/merging.html)
- [pandas API reference: `concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html)
- [pandas API reference: `to_numeric`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)

## 🧭 Takeaways

- Concatenation stacks repeated records; joins connect related entities.
- Schema checks prevent quiet report drift.
- Source labels make combined data auditable.
- Public report tables should carry only the columns needed for the analysis.
