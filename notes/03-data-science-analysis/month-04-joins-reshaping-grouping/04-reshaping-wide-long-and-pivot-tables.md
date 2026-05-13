# Reshaping Wide, Long, And Pivot Tables

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain wide data and long data in everyday language.
- Use `melt` to turn repeated metric columns into rows.
- Use `pivot_table` to make report-friendly summaries.
- Choose reshape operations based on the question being answered.
- Protect private identifiers before reshaping data for public reporting.

## 🧠 Layman Explanation

Imagine a spreadsheet where each month has its own column: `jan_sales`, `feb_sales`, and `mar_sales`. That is wide data. It is easy for a person to scan, but harder for code to group by month.

Long data stores one row per observation: customer, month, metric, and value. It is longer on the screen, but easier for analysis.

> Key mental model: wide data is often for reading; long data is often for calculating.

## 🌍 Why This Matters

Analysts constantly reshape data. A product manager may send a wide target sheet. A dashboard may need long rows. A finance report may need a pivot table with categories as rows and months as columns.

Professional data work does not reshape blindly. You first decide what one row should mean after the reshape. You also remove private columns before producing report-ready tables, because reshaping can spread sensitive values across more outputs.

## 📚 Concept Walkthrough

| Shape | Plain Meaning | Best For | Watch Out For |
|---|---|---|---|
| Wide | Many measurements across columns | Human-readable reports | Harder repeated calculations |
| Long | One observation per row | Grouping, charting, filtering | More rows to inspect |
| Pivot table | Aggregated values arranged as a matrix | Business summaries | Duplicate combinations need aggregation |
| Melt | Wide columns become row values | Normalizing repeated columns | Identifier columns must be chosen carefully |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


MONTHLY_TARGETS = """region,category,jan_target,feb_target,mar_target,owner_email
North,Books,12000,13000,12500,north-books@example.com
North,Games,8000,8500,8700,north-games@example.com
South,Books,7000,7200,7600,south-books@example.com
South,Games,5400,5600,5900,south-games@example.com
"""


def load_targets(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def make_long_targets(targets: pd.DataFrame) -> pd.DataFrame:
    public_columns = ["region", "category", "jan_target", "feb_target", "mar_target"]
    safe_targets = targets.loc[:, public_columns].copy()

    long_targets = safe_targets.melt(
        id_vars=["region", "category"],
        value_vars=["jan_target", "feb_target", "mar_target"],
        var_name="month",
        value_name="target",
    )
    long_targets["month"] = long_targets["month"].str.replace("_target", "", regex=False)
    long_targets["target"] = pd.to_numeric(long_targets["target"], errors="raise")
    return long_targets


def make_target_matrix(long_targets: pd.DataFrame) -> pd.DataFrame:
    matrix = long_targets.pivot_table(
        index="category",
        columns="month",
        values="target",
        aggfunc="sum",
        fill_value=0,
    )
    return matrix.loc[:, ["jan", "feb", "mar"]]


targets = load_targets(MONTHLY_TARGETS)
long_targets = make_long_targets(targets)
target_matrix = make_target_matrix(long_targets)

print(long_targets)
print(target_matrix)
```

The example removes `owner_email` before reshaping. The report needs region, category, month, and target. It does not need the person who owns the internal target sheet.

## 🔁 Choosing The Right Reshape

| Question | Better Shape | Tool |
|---|---|---|
| "What is each row's month?" | Long | `melt` |
| "Can I chart month on the x-axis?" | Long | `melt` |
| "What target table can leadership scan?" | Wide summary | `pivot_table` |
| "What if region/category/month repeats?" | Aggregated pivot | `pivot_table(..., aggfunc=...)` |

## ⚠️ Common Mistakes

- Melting every column, including private names or emails.
- Forgetting to convert melted values from strings to numbers.
- Using `pivot` when duplicate combinations require aggregation.
- Treating a pivot table as raw data instead of a summary.
- Losing month order and publishing columns in alphabetical or accidental order.

## 💡 Reminder

Before reshaping, write the row meaning you want after the operation.

## 🧼 Clean-Code Lens

- Keep reshape logic in named functions such as `make_long_targets`.
- Create a safe column list before reshaping.
- Convert numeric values after the shape is correct.
- Use `pivot_table` when duplicates are possible.
- Reorder report columns intentionally so readers do not guess.

## 🧪 Practice Tasks

1. Add an `apr_target` column and update the long and matrix outputs.
2. Add a second `North,Books` row and explain why `pivot_table` can still summarize it.
3. Change the matrix to show regions as rows and months as columns.
4. Add a blank target value and decide whether it should become zero or a warning.
5. Explain why `owner_email` should stay out of the public matrix.

## ✅ Knowledge Check

1. What is the difference between wide and long data?
2. Why is long data useful for grouping and charting?
3. What does `melt` do to repeated month columns?
4. Why might `pivot_table` be safer than `pivot` for business data?
5. Why should private owner fields be removed before reshaping?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: value_vars, month cleanup, column order
END

TASK 2
BEGIN
  CONSIDER: duplicate combination, aggfunc sum, report meaning
END

TASK 3
BEGIN
  CONSIDER: index region, columns month, values target
END

TASK 4
BEGIN
  CONSIDER: missing value, business rule, warning versus fill
END

TASK 5
BEGIN
  CONSIDER: least data, private contact, public summary
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 string methods documentation](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [pandas User Guide: Reshaping and pivot tables](https://pandas.pydata.org/pandas-docs/stable/user_guide/reshaping.html)
- [pandas API reference: `DataFrame.melt`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.melt.html)
- [pandas API reference: `pivot_table`](https://pandas.pydata.org/docs/reference/api/pandas.pivot_table.html)

## 🧭 Takeaways

- Wide data is readable; long data is usually easier to analyze.
- `melt` normalizes repeated columns into row values.
- `pivot_table` creates report matrices and can aggregate duplicates.
- Reshaping should include privacy review and clear row meaning.
