# Loading CSVs And Checking Analysis Schema

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Load CSV data with pandas while keeping validation explicit.
- Explain what an analysis schema is in plain language.
- Check required columns before doing calculations.
- Convert date and numeric columns intentionally.
- Raise clear errors when a file cannot support the analysis question.

## ðŸ§  Layman Explanation

An analysis schema is the checklist of columns and meanings your analysis expects. If you plan to summarize sales by region, your table needs a region column and a sale amount column. If either column is missing, the responsible answer is not "try anyway"; it is "this file does not match the analysis contract."

> Key mental model: schema checks keep a notebook from becoming a guessing machine.

pandas can load many files quickly, but it cannot know which columns your business question needs. You still need to write the boundary.

## ðŸŒ Why This Matters

Real CSV exports change. A teammate may rename `amount` to `gross_amount`, remove `region`, add extra notes, or export dates in a new format. Without schema checks, a notebook may silently produce wrong numbers or crash halfway through a meeting.

## ðŸ“š Concept Walkthrough

| Idea | Plain Meaning | Professional Habit |
|---|---|---|
| Required column | A column the analysis cannot work without | Check it before calculations |
| Optional column | Helpful but not required | Handle absence deliberately |
| Type conversion | Turning text-like imported values into dates or numbers | Convert at a named boundary |
| Validation error | A clear stop when the input is not usable | Explain what is missing |
| Analysis contract | The file shape needed by the question | Document it near the loader |

## ðŸ’» Code Example

```python
from io import StringIO

import pandas as pd


REQUIRED_COLUMNS = {"order_id", "order_date", "region", "product", "quantity", "unit_price"}


def load_sales(csv_text: str) -> pd.DataFrame:
    sales = pd.read_csv(StringIO(csv_text), dtype={"order_id": "string", "region": "string", "product": "string"})
    missing_columns = REQUIRED_COLUMNS.difference(sales.columns)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Sales file is missing required columns: {missing}")

    prepared = sales.assign(
        order_date=pd.to_datetime(sales["order_date"], format="%Y-%m-%d", errors="raise"),
        quantity=pd.to_numeric(sales["quantity"], errors="raise"),
        unit_price=pd.to_numeric(sales["unit_price"], errors="raise"),
    )

    if (prepared["quantity"] <= 0).any():
        raise ValueError("Sales file contains non-positive quantities")
    if (prepared["unit_price"] < 0).any():
        raise ValueError("Sales file contains negative unit prices")

    return prepared


CSV_TEXT = """order_id,order_date,region,product,quantity,unit_price
S001,2026-04-01,North,Notebook,2,120.50
S002,2026-04-02,South,Keyboard,1,89.99
"""

print(load_sales(CSV_TEXT).dtypes.astype(str).to_dict())
```

The loader does three jobs: read, validate columns, and convert known analysis fields. Later calculations can trust that these basics were checked.

## ðŸ§¾ Schema Decision Table

| Column | Required? | Expected Meaning | Validation |
|---|---:|---|---|
| `order_id` | Yes | One sale/order identifier | Present as text |
| `order_date` | Yes | Date of the sale | Parse with known format |
| `region` | Yes | Reporting segment | Present as text |
| `quantity` | Yes | Units sold | Numeric and positive |
| `unit_price` | Yes | Price per unit | Numeric and not negative |
| `customer_email` | No | Private contact data | Avoid in shared summaries |

## âš ï¸ Common Mistakes

- Loading a file and immediately calculating without checking required columns.
- Letting date parsing guess formats that should be explicit.
- Treating money-like values as harmless floats without explaining precision limits.
- Keeping private optional columns in published analysis output.
- Catching every exception and hiding the real data problem.

## ðŸ’¡ Reminder

The loader is a contract boundary. Make it strict enough that the rest of the analysis can be simpler.

## ðŸ§¼ Clean-Code Lens

- Put required columns in a named constant.
- Keep validation errors specific and actionable.
- Use `.assign()` to make conversion steps visible.
- Separate raw loading from later summaries.
- Keep privacy-sensitive optional fields out of default reports.

## ðŸ§ª Practice Tasks

1. Add a `discount` column and decide whether it is required or optional.
2. Add a bad date value and predict where the loader fails.
3. Add a negative `unit_price` and write the expected error in plain English.
4. Explain why `customer_email` should not appear in a published summary table.
5. Add `sales_channel` as an optional column and include it only when present.

## âœ… Knowledge Check

1. What is an analysis schema?
2. Why should required columns be checked before calculations?
3. Why does the example use explicit date parsing?
4. What is the difference between a missing column and a missing value?
5. Why are clear validation errors part of professional analysis?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: business question, required set, optional handling
END

TASK 2
BEGIN
  CONSIDER: date parsing boundary, explicit format, stop early
END

TASK 3
BEGIN
  CONSIDER: unit_price check, negative value, ValueError
END

TASK 4
BEGIN
  CONSIDER: privacy, raw identifier, aggregate summary only
END

TASK 5
BEGIN
  CONSIDER: if column in sales.columns, avoid required failure
END
```

## ðŸ”— Resources

- [Python 3.14 Exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas `read_csv` API reference](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.read_csv.html)
- [pandas `to_datetime` API reference](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.to_datetime.html)
- [pandas `to_numeric` API reference](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.to_numeric.html)

## ðŸ§­ Takeaways

- pandas loading still needs a clear analysis contract.
- Required columns should be checked before summaries.
- Type conversion belongs at an explicit boundary.
- Strict loaders prevent quiet notebook mistakes.
