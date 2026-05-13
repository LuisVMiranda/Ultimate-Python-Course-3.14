# pandas DataFrames, Series, And First Inspection

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain pandas, `DataFrame`, and `Series` in everyday language.
- Load a tiny CSV-like dataset into pandas.
- Inspect rows, columns, shape, and dtypes without exposing sensitive data.
- Describe why pandas inspection must still start from a data question.
- Write a small first-inspection helper for a sales dataset.

## ðŸ§  Layman Explanation

pandas is a Python library for working with tables. If a spreadsheet is a grid you can click, a pandas `DataFrame` is a grid you can inspect, calculate, reshape, and summarize with code. A `Series` is one labeled column from that grid.

> Key mental model: pandas gives you powerful table tools, but it does not decide whether the table is trustworthy.

In Month 01, you inspected CSV files with Python's standard library. pandas does not replace that thinking. It gives you faster table operations once you already know what the rows, columns, and risks mean.

## ðŸŒ Why This Matters

Analysts and data scientists often receive exports from sales systems, support systems, survey tools, marketing platforms, or finance tools. pandas helps them answer questions quickly, but quick work can become dangerous if the analyst publishes raw private data, trusts a wrong column type, or treats a small sample as a full business truth.

## ðŸ“š Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| `DataFrame` | A table with labeled rows and columns | Sales rows with `region`, `product`, and `amount` |
| `Series` | One labeled column or one vector of values | The `amount` column |
| Index | Row labels managed by pandas | Useful for alignment, but not automatically a business ID |
| dtype | pandas' best current type for a column | Helps find text, numbers, dates, and missing values |
| Shape | Row count and column count | Fast first check after loading |

## ðŸ’» Code Example

This example uses `io.StringIO` so the lesson is runnable without a separate file.

```python
from io import StringIO

import pandas as pd


SALES_CSV = """order_id,region,product,amount
S001,North,Notebook,120.50
S002,South,Keyboard,89.99
S003,North,Mouse,42.00
"""


def first_inspection(csv_text: str) -> dict[str, object]:
    sales = pd.read_csv(StringIO(csv_text))

    return {
        "rows": int(sales.shape[0]),
        "columns": list(sales.columns),
        "dtypes": {column: str(dtype) for column, dtype in sales.dtypes.items()},
        "sample_regions": sorted(sales["region"].dropna().unique().tolist()),
    }


print(first_inspection(SALES_CSV))
```

The function returns structure and a safe category preview. It does not print every row, and it does not claim that North is the best region just because two sample rows mention North.

## ðŸ§­ Reading The Output

| Output Field | What It Helps You Check | What It Does Not Prove |
|---|---|---|
| `rows` | Whether the load size is plausible | That the export is complete |
| `columns` | Whether expected headers exist | That each column means what you think |
| `dtypes` | How pandas currently interpreted values | That every value is clean |
| `sample_regions` | Which categories appear in the sample | That the sample represents the business |

## âš ï¸ Common Mistakes

- Treating pandas as a replacement for understanding the dataset.
- Using `head()` screenshots that reveal customer names, emails, or account IDs.
- Assuming pandas' inferred dtype is always the correct business type.
- Confusing the pandas index with a real business identifier.
- Drawing conclusions from a tiny example used only for learning.

## ðŸ’¡ Reminder

Start every pandas session by asking: What does one row mean, what question am I answering, and what data must stay private?

## ðŸ§¼ Clean-Code Lens

- Put inspection logic in a named helper instead of leaving it as scattered notebook cells.
- Convert pandas and NumPy values to plain Python values when building reports.
- Preview categories, counts, and types before previewing raw rows.
- Keep private identifiers out of shared output.
- Name `DataFrame` variables after the row meaning, such as `sales`, `orders`, or `tickets`.

## ðŸ§ª Practice Tasks

1. Add a `channel` column to `SALES_CSV` and include its unique values in the inspection output.
2. Add a blank `amount` value and inspect how the dtype changes.
3. Explain why `order_id` should not become the pandas index automatically.
4. Write a one-sentence data question this dataset could answer.
5. Identify one field that would require privacy review if it were added.

## âœ… Knowledge Check

1. What is the difference between a `DataFrame` and a `Series`?
2. Why is dtype inspection useful but not final proof?
3. What does `sales.shape[0]` count?
4. Why should shared inspection output avoid raw customer identifiers?
5. What does the code example prove, and what does it not prove?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: channel header, unique values, sorted list, safe preview
END

TASK 2
BEGIN
  CONSIDER: missing value, numeric inference, dtype string, review needed
END

TASK 3
BEGIN
  CONSIDER: business ID, row label, duplicates, export order
END

TASK 4
BEGIN
  CONSIDER: region totals, product counts, small-sample limits
END

TASK 5
BEGIN
  CONSIDER: customer_email, phone, address, account_id
END
```

## ðŸ”— Resources

- [Python 3.14 Data Structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pandas documentation](https://pandas.pydata.org/pandas-docs/stable/)
- [pandas User Guide: Intro to data structures](https://pandas.pydata.org/docs/user_guide/dsintro.html)
- [pandas User Guide: 10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html)

## ðŸ§­ Takeaways

- A pandas `DataFrame` is a programmable table.
- A `Series` is a labeled column or vector.
- First inspection should reveal structure, not private raw data.
- pandas makes analysis faster, but professional judgment still comes first.

