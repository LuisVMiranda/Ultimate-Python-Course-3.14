# Reading Spreadsheets And Validating Rows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read workbook rows with explicit expected headers.
- Validate row values before using them in reports.
- Produce row-numbered errors for spreadsheet cleanup.
- Avoid trusting spreadsheet cells just because a file opens successfully.
- Explain why validation matters before document generation.

## 🧠 Layman Explanation

Reading a spreadsheet is like receiving a form from another person. The form may look fine, but a required box might be empty, a number might be typed as text, or a column might have been renamed. Python should check the form before using it.

> Key mental model: opening a workbook proves the file is readable; validation proves the data is usable.

## 🌍 Why This Matters

Office automation often sits between human editing and official reporting. If a person changes a header, leaves a blank value, or types "ten" instead of `10`, a script can create a misleading report. Good validation catches problems early and tells the user exactly what to fix.

This lesson uses a small inventory workbook. The pattern applies to timesheets, invoice trackers, survey exports, QA checklists, and support queues.

## 📚 Concept Walkthrough

| Validation Step | What It Checks | Why It Helps |
|---|---|---|
| Header check | Required columns are present | Prevents reading the wrong cell as the wrong meaning. |
| Blank check | Required values are not empty | Stops incomplete report rows. |
| Type conversion | Text becomes `int`, `Decimal`, or `date` deliberately | Keeps calculations honest. |
| Range rule | Values are inside expected limits | Flags impossible or suspicious entries. |
| Row-numbered error | Error includes spreadsheet row number | Helps humans fix the workbook quickly. |

## 💻 Code Example

This example creates a sample workbook, reads it back, and validates every row before returning clean records.

```python
from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import Workbook, load_workbook


EXPECTED_HEADERS = ["Item", "Quantity", "Unit Cost"]


def create_sample_inventory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Inventory"
    sheet.append(EXPECTED_HEADERS)
    sheet.append(["Keyboard", 10, "29.90"])
    sheet.append(["Mouse", 15, "14.50"])
    workbook.save(path)


def parse_money(value: object, row_number: int) -> Decimal:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Row {row_number}: unit cost is not a valid decimal") from exc
    if amount < Decimal("0"):
        raise ValueError(f"Row {row_number}: unit cost cannot be negative")
    return amount


def read_inventory(path: Path) -> list[dict[str, object]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["Inventory"]
    rows = list(sheet.iter_rows(values_only=True))
    headers = list(rows[0])
    if headers != EXPECTED_HEADERS:
        raise ValueError(f"Expected headers {EXPECTED_HEADERS}, got {headers}")

    records: list[dict[str, object]] = []
    for row_number, row in enumerate(rows[1:], start=2):
        item, quantity, unit_cost = row
        if not item:
            raise ValueError(f"Row {row_number}: item is required")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError(f"Row {row_number}: quantity must be a non-negative integer")
        records.append({
            "item": str(item),
            "quantity": quantity,
            "unit_cost": parse_money(unit_cost, row_number),
        })
    return records


if __name__ == "__main__":
    workbook_path = Path("generated-office-output") / "inventory.xlsx"
    create_sample_inventory(workbook_path)
    for record in read_inventory(workbook_path):
        print(record)
```

## ⚠️ Common Mistakes

- Reading columns by position without checking headers.
- Converting money-like values to `float` instead of `Decimal`.
- Reporting only "invalid workbook" instead of row-specific errors.
- Ignoring blank rows or merged cells without a documented rule.
- Using `data_only=True` without understanding that formula results depend on the workbook's saved state.

## 💡 Reminder

Validation errors should help the spreadsheet owner fix the file, not force them to guess what went wrong.

## 🧼 Clean-Code Lens

- Keep expected headers in one named constant.
- Use small parsing functions for tricky values.
- Include spreadsheet row numbers in errors.
- Return clean records instead of workbook objects from business logic.
- Close or release large workbook reads promptly in larger scripts.

## 🧪 Practice Tasks

1. Add a `Category` column and validate that it is not blank.
2. Add a maximum quantity rule for suspicious rows.
3. Collect all row errors instead of stopping at the first one.
4. Add a summary function that calculates inventory value by item.

## ✅ Knowledge Check

1. Why is a header check important before reading rows?
2. Why does the example use `Decimal` for unit cost?
3. What does a row-numbered error help the user do?
4. What is the difference between a readable workbook and valid data?
5. Why can formula cells require extra care when using `data_only=True`?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: renamed columns, wrong positions, meaning mismatch
END

CHECK 2
BEGIN
  CONSIDER: money-like precision, avoid binary float surprises
END

CHECK 3
BEGIN
  CONSIDER: repair workflow, exact spreadsheet location
END

CHECK 4
BEGIN
  CONSIDER: file format success versus business rule success
END

CHECK 5
BEGIN
  CONSIDER: cached formula value, spreadsheet recalculation state
END
```

## 🔗 Resources

- [Official Python 3.14 decimal documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [openpyxl official tutorial](https://openpyxl.readthedocs.io/en/3.1/tutorial.html)

## 🧭 Takeaways

- Spreadsheet validation is a business rule boundary.
- Clear errors are part of the product, not an afterthought.
- Clean records should be created before report generation starts.

