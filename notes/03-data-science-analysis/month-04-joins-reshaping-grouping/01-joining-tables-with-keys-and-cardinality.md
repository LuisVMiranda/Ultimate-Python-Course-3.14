# Joining Tables With Keys And Cardinality

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why analysts split business data across related tables.
- Identify primary keys and foreign keys in everyday language.
- Describe one-to-one, one-to-many, many-to-one, and many-to-many relationships.
- Inspect table relationships before joining data.
- Protect private customer fields when planning a report.

## 🧠 Layman Explanation

Imagine a store keeps one notebook for customers and another notebook for orders. The order notebook does not need to repeat a customer's full name, email, and address on every row. It can store a customer ID that points to the customer notebook.

That ID is the bridge. Joining tables means using the bridge carefully.

> Key mental model: a join is a lookup with consequences; if the relationship is wrong, the report becomes wrong.

## 🌍 Why This Matters

Real business data is rarely one perfect spreadsheet. Sales systems often separate customers, orders, products, returns, support tickets, and payments. Analysts must combine those tables without accidentally duplicating revenue, losing rows, or exposing private identifiers.

Professional analysis starts by asking: "What row does this table represent?" A customer table has one row per customer. An order table has one row per order. A line-item table may have many rows per order. If those row meanings are mixed up, a chart can look polished and still be false.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Business Example |
|---|---|---|
| Primary key | A value that identifies one row in its own table | `customer_id` in a customer table |
| Foreign key | A value that points to another table | `customer_id` in an orders table |
| Cardinality | The expected relationship shape | Many orders can belong to one customer |
| Dimension table | A lookup table with descriptive attributes | Products with category and cost |
| Fact table | A table of events or transactions | Orders, returns, payments |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


CUSTOMERS = """customer_id,customer_name,email,region
C001,Ada Lovelace,ada@example.com,North
C002,Grace Hopper,grace@example.com,West
C003,Katherine Johnson,katherine@example.com,South
"""

ORDERS = """order_id,customer_id,order_total
O1001,C001,120.00
O1002,C001,35.50
O1003,C002,89.99
O1004,C999,42.00
"""


def load_table(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def relationship_profile(customers: pd.DataFrame, orders: pd.DataFrame) -> dict[str, object]:
    customer_ids = set(customers["customer_id"])
    order_customer_ids = set(orders["customer_id"])
    return {
        "customer_rows": int(len(customers)),
        "order_rows": int(len(orders)),
        "customer_id_is_unique": bool(customers["customer_id"].is_unique),
        "orders_per_customer": orders["customer_id"].value_counts().to_dict(),
        "unmatched_order_customer_ids": sorted(order_customer_ids - customer_ids),
        "private_customer_columns": ["customer_name", "email"],
    }


customers = load_table(CUSTOMERS)
orders = load_table(ORDERS)
print(relationship_profile(customers, orders))
```

This code does not join anything yet. It profiles the relationship first. The unmatched `C999` tells you that at least one order points to a customer that is not present in the customer table.

## 🧾 Relationship Checklist

| Question | Why It Matters | Safer Habit |
|---|---|---|
| What does one row mean? | Prevents accidental double-counting | Write a one-row definition for each table |
| Is the key unique? | Protects lookup table assumptions | Check `.is_unique` before joining |
| Can a key be missing? | Reveals data quality issues | Count null and unmatched keys |
| Are private fields needed? | Reduces exposure | Join private fields only when required |

## ⚠️ Common Mistakes

- Joining tables before checking key uniqueness.
- Assuming every ID in a fact table exists in the lookup table.
- Treating customer names as stable keys instead of using IDs.
- Publishing joined tables that include names and emails unnecessarily.
- Confusing a many-to-one join with a many-to-many join.

## 💡 Reminder

Before joining, define the row meaning and expected relationship shape.

## 🧼 Clean-Code Lens

- Keep loading, profiling, joining, and reporting in separate functions.
- Name key columns explicitly instead of relying on accidental shared column names.
- Return relationship profiles that can be reviewed and tested.
- Treat names, emails, addresses, and customer IDs as sensitive unless the report truly needs them.
- Prefer synthetic examples for portfolio reports.

## 🧪 Practice Tasks

1. Add a `product_id` table and profile whether every order references a known product.
2. Add a duplicate customer ID and explain why it breaks a many-to-one customer lookup.
3. Count orders whose `customer_id` is blank or missing.
4. Write a one-sentence row definition for a customers table, orders table, and returns table.
5. Decide which customer columns should be excluded from a public regional sales report.

## ✅ Knowledge Check

1. What is the difference between a primary key and a foreign key?
2. Why should key uniqueness be checked before a join?
3. What does "many orders to one customer" mean?
4. Why is customer email risky in a public report?
5. What warning does `C999` create in the sample data?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: product table, product_id key, unmatched order IDs
END

TASK 2
BEGIN
  CONSIDER: duplicate dimension key, many_to_one violation
END

TASK 3
BEGIN
  CONSIDER: isna, blank strings, required foreign key
END

TASK 4
BEGIN
  CONSIDER: one row per customer, one row per order, one row per return
END

TASK 5
BEGIN
  CONSIDER: least data, aggregate region, no email, no customer name
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `set` types documentation](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide: Merge, join, concatenate and compare](https://pandas.pydata.org/pandas-docs/stable/user_guide/merging.html)
- [pandas API reference: `Series.value_counts`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html)

## 🧭 Takeaways

- Joins depend on the meaning of rows, not just matching column names.
- Primary keys identify rows; foreign keys point to rows elsewhere.
- Relationship profiling should happen before the merge.
- Privacy review belongs in the join plan, not only at export time.
