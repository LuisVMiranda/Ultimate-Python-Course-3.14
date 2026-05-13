# Safe Merge Validation And Missing Matches

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pandas.merge` to combine related tables.
- Choose join types based on the analysis question.
- Use `validate=` to enforce expected relationship cardinality.
- Use `indicator=True` to inspect unmatched rows.
- Explain why null join keys and many-to-many joins need extra caution.

## 🧠 Layman Explanation

A merge is like matching two guest lists. If one list says "ticket number" and the other list says "ticket number," you can match people to tickets. But you still need to know whether each ticket appears once, whether some people have no ticket, and whether any ticket number is blank.

> Key mental model: a safe merge proves what matched, what did not match, and what relationship was expected.

## 🌍 Why This Matters

Business reports often answer questions like "How much revenue came from each region?" That requires joining orders to customers. If the customer table has duplicate IDs, one order can become two rows. If an inner join drops unmatched orders, revenue can shrink silently. If a left join keeps unmatched orders, region may be missing and must be reported honestly.

The pandas `merge` API includes validation tools that professional analysts should use early, especially for reports that affect staffing, pricing, inventory, or leadership decisions.

## 📚 Concept Walkthrough

| Join Type | Plain Meaning | Use Case | Risk |
|---|---|---|---|
| Inner | Keep only matches from both tables | Known complete lookup | Silently drops unmatched fact rows |
| Left | Keep every row from the left table | Orders remain the source of truth | Missing lookup fields need review |
| Outer | Keep all rows from both tables | Reconciliation | Can produce many missing values |
| Cross | Pair every row with every row | Scenario grids | Explodes row counts quickly |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


CUSTOMERS = """customer_id,region
C001,North
C002,West
C003,South
"""

ORDERS = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C001,35.50
O1003,C002,89.99
O1004,C999,42.00
"""


def read_csv_text(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def merge_orders_to_customers(orders: pd.DataFrame, customers: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    merged = orders.merge(
        customers,
        how="left",
        on="customer_id",
        validate="many_to_one",
        indicator=True,
    )
    audit = merged["_merge"].value_counts().reindex(["both", "left_only", "right_only"], fill_value=0)
    clean = merged.drop(columns=["_merge"]).copy()
    clean["order_total"] = pd.to_numeric(clean["order_total"], errors="raise")
    return clean, audit.astype(int).to_dict()


orders = read_csv_text(ORDERS)
customers = read_csv_text(CUSTOMERS)
merged_orders, merge_audit = merge_orders_to_customers(orders, customers)

print(merged_orders)
print(merge_audit)
```

The left join keeps every order. The `validate="many_to_one"` argument says many orders may match one customer, but the customer table must not contain duplicate customer IDs. The audit dictionary makes unmatched rows visible.

## 🔍 Validation Choices

| Expected Relationship | pandas `validate=` Value | Example |
|---|---|---|
| One row matches one row | `"one_to_one"` | Employee ID to employee profile |
| One left row can match many right rows | `"one_to_many"` | Customer to many orders |
| Many left rows match one right row | `"many_to_one"` | Orders to customer region |
| Many rows can match many rows | `"many_to_many"` | Tags to articles, usually needs bridge table |

## ⚠️ Common Mistakes

- Using an inner join because it "looks cleaner" while losing unmatched orders.
- Ignoring `_merge` counts after a left or outer join.
- Using `many_to_many` without proving that duplicated rows are intended.
- Joining on blank or null keys without checking them first.
- Trusting row counts after a merge without comparing them to the source table.

## 💡 Reminder

Every merge should answer two questions: which rows matched, and which rows did not?

## 🧼 Clean-Code Lens

- Wrap merges in named functions that state the expected relationship.
- Keep audit counts near the report output.
- Convert numeric columns after merge validation so errors are clear.
- Do not expose names, emails, or raw IDs in the final public report unless needed.
- Prefer `validate=` and `indicator=True` over manual guessing.

## 🧪 Practice Tasks

1. Change the merge to `how="inner"` and explain which order disappears.
2. Add a duplicate `C001` customer row and predict what `validate="many_to_one"` should do.
3. Add a `right_only` customer by using an outer join and inspect `_merge` counts.
4. Add a blank `customer_id` in the order table and explain why it must be reported.
5. Write a report warning for unmatched orders.

## ✅ Knowledge Check

1. What does a left join preserve?
2. Why is `validate="many_to_one"` appropriate for orders joined to customers?
3. What does `indicator=True` add to a merge result?
4. Why can an inner join be dangerous in a revenue report?
5. What should an analyst do with unmatched order rows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: inner join, unmatched C999, lower row count
END

TASK 2
BEGIN
  CONSIDER: duplicate customer_id, many_to_one error
END

TASK 3
BEGIN
  CONSIDER: outer join, right_only, reconciliation
END

TASK 4
BEGIN
  CONSIDER: missing foreign key, data quality warning
END

TASK 5
BEGIN
  CONSIDER: warning text, count, affected metric
END
```

## 🔗 Resources

- [Python 3.14 exceptions documentation](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [pandas API reference: `merge`](https://pandas.pydata.org/docs/reference/api/pandas.merge.html)
- [pandas User Guide: Merge, join, concatenate and compare](https://pandas.pydata.org/pandas-docs/stable/user_guide/merging.html)
- [pandas API reference: `to_numeric`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)

## 🧭 Takeaways

- Safe joins are explicit about join type and expected cardinality.
- `validate=` catches relationship mistakes before they become metrics.
- `_merge` counts make missing matches visible.
- Report warnings are part of honest analysis, not optional decoration.
