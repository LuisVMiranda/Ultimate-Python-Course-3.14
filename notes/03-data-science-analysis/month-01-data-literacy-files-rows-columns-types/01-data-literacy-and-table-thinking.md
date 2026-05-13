# Data Literacy And Table Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a dataset is in everyday language.
- Identify rows, columns, headers, and values in a table.
- Describe why a data question should come before analysis.
- Spot early risks in messy or sensitive data.
- Write a small table-inspection function in Python.

## 🧠 Layman Explanation

A dataset is a collection of observations. In a table, each row is one observation and each column is one detail about that observation. If the table describes sales, one row might be one sale, and columns might include date, region, item, quantity, and price.

> Key mental model: a table is not truth; it is a structured record of what someone chose to collect.

Data literacy means reading a table carefully before making claims. A beginner may see "average sale: 42" and rush to explain why. A professional first asks what the rows represent, which values are missing, whether the columns mean what they appear to mean, and whether private data is present.

## 🌍 Why This Matters

Analysts, data scientists, reporting engineers, product teams, finance teams, and operations teams all make decisions from tables. Bad table reading leads to wrong dashboards, unfair performance reviews, bad forecasts, privacy leaks, and confident reports that cannot survive review.

This month starts without pandas on purpose. Before using larger tools, you need the table-thinking habits that make every later tool safer.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Dataset | A collection of records | A CSV of customer support tickets |
| Row | One observation | One ticket, sale, survey response, or shipment |
| Column | One attribute | Ticket category, sale amount, response time |
| Header | Column name row | Tells code and humans what each value means |
| Value | One cell | `"North"`, `"42"`, or an empty cell |
| Data question | The reason for analysis | "Which product has the most returns?" |

## 💻 Code Example

This first example uses a list of dictionaries. In the next lesson, the rows will come from a CSV file.

```python
from collections import Counter


def summarize_regions(rows: list[dict[str, str]]) -> dict[str, int]:
    regions = Counter()

    for row in rows:
        region = row.get("region", "").strip()
        if region:
            regions[region] += 1

    return dict(regions)


sales_rows = [
    {"sale_id": "S001", "region": "North", "amount": "120.50"},
    {"sale_id": "S002", "region": "South", "amount": "89.99"},
    {"sale_id": "S003", "region": "North", "amount": "42.00"},
]

print(summarize_regions(sales_rows))
```

The function does not pretend to explain why the North region appears twice. It only counts what the rows say.

## 🧭 From Question To Table

| Data Question | Needed Row Meaning | Needed Columns |
|---|---|---|
| Which region sold the most? | One row per sale | `region`, `amount` |
| Which product gets returned often? | One row per return or order | `product`, `returned` |
| Which tickets wait longest? | One row per support ticket | `created_at`, `closed_at`, `priority` |

## ⚠️ Common Mistakes

- Treating column names as obvious without checking definitions.
- Mixing row meanings, such as one row per customer in one file and one row per order in another.
- Drawing conclusions from three sample rows.
- Ignoring missing values because they are inconvenient.
- Showing private identifiers in screenshots or reports.

## 💡 Reminder

Before calculating, say what one row means and what question the table can actually answer.

## 🧼 Clean-Code Lens

- Name lists after the row meaning, such as `sales_rows` or `ticket_rows`.
- Keep counting logic separate from printing.
- Strip text values before comparing categories.
- Avoid logging full rows when they may contain private data.
- Return plain dictionaries when they make reports easier to review.

## 🧪 Practice Tasks

1. Write a one-sentence data question for a table of job applications.
2. List three columns that table would need.
3. Explain what one row should represent.
4. Add a second category-counting function for `status`.
5. Identify one column name that would need privacy review before sharing.

## ✅ Knowledge Check

1. What is the difference between a row and a column?
2. Why is "one row means one sale" an important statement?
3. Why should a data question come before analysis?
4. What does the code example count, and what does it not prove?
5. Why can private identifiers make a simple report risky?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: decision, audience, measurable table evidence
END

TASK 2
BEGIN
  CONSIDER: applicant_id, role, status, date, source
END

TASK 3
BEGIN
  CONSIDER: one application, not one person across all time
END

TASK 4
BEGIN
  CONSIDER: Counter, strip, skip blanks, dictionary-shaped result
END

TASK 5
BEGIN
  CONSIDER: name, email, phone, address, demographic data
END
```

## 🔗 Resources

- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 Data Structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)

## 🧭 Takeaways

- Tables need interpretation before calculation.
- A row meaning is part of the data contract.
- Counts are observations, not explanations.
- Privacy review starts as soon as data includes people, accounts, or operations.
