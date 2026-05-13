# 02 - Loading Local CSV Inventory Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why CSV files are common in desktop workflows.
- Read local inventory rows with `csv.DictReader`.
- Validate required columns before building records.
- Convert text quantities into integers safely.
- Report loading problems without exposing private file contents.

## 🧠 Layman Explanation

A CSV file is a simple spreadsheet saved as text. Each line is a row, and commas separate the columns. Many desktop tools use CSV because it moves easily between spreadsheets, reports, scripts, and small apps.

Loading CSV into a GUI should feel like checking a delivery box. First confirm the expected labels are present. Then inspect each item. Do not put damaged records on the display shelf.

> Mental model: CSV loading is receiving inventory; validate the shipment before it reaches the table.

## 🌍 Why This Matters

Workplace desktop utilities often start as "open this export and help me inspect it." If the app accepts malformed rows silently, users may make decisions from bad data. If it crashes, users lose trust.

The `csv` module handles quoting, commas inside values, and spreadsheet-like formatting better than splitting strings by comma. Python's documentation also recommends opening real CSV files with `newline=""` so the module can manage line endings consistently.

## 📚 Concept Walkthrough

| Step | Purpose | Professional Habit |
|---|---|---|
| Open file with encoding | Decode text predictably | Use `encoding="utf-8"` |
| Use `newline=""` | Let `csv` manage line endings | Avoid extra blank rows on Windows |
| Check columns | Catch wrong files early | Compare required headers |
| Validate values | Reject bad records | Convert quantities intentionally |
| Return records | Keep GUI separate | Do not create widgets in loader |

## 💻 Code Example

Save this as `load_inventory_csv.py`.

```python
import csv
from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = {"sku", "name", "category", "quantity", "reorder_level"}


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int


def parse_positive_int(value: str, field_name: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a whole number.") from exc
    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return number


def item_from_row(row: dict[str, str]) -> InventoryItem:
    sku = row["sku"].strip()
    name = row["name"].strip()
    category = row["category"].strip()
    if not sku or not name or not category:
        raise ValueError("SKU, name, and category are required.")
    return InventoryItem(
        sku=sku,
        name=name,
        category=category,
        quantity=parse_positive_int(row["quantity"].strip(), "quantity"),
        reorder_level=parse_positive_int(row["reorder_level"].strip(), "reorder level"),
    )


def load_inventory(path: Path) -> list[InventoryItem]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        headers = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - headers
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}.")
        return [item_from_row(row) for row in reader]


def write_sample(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "sku,name,category,quantity,reorder_level\n"
        "LAB-001,Printer labels,Supplies,8,10\n"
        "OPS-014,USB-C cable,Equipment,15,5\n",
        encoding="utf-8",
    )


def main() -> None:
    path = Path(".generated-desktop-gui-month04") / "inventory.csv"
    write_sample(path)
    for item in load_inventory(path):
        print(f"{item.sku}: {item.name} ({item.quantity})")


if __name__ == "__main__":
    main()
```

The loader returns data. It does not decide how a table should look. That boundary keeps the file rules reusable in tests and future GUI code.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Using `line.split(",")` | Breaks quoted CSV values | Use `csv.DictReader` |
| Trusting every column | Wrong files look valid | Check required headers |
| Leaving numbers as strings | Sorting and comparisons break | Convert quantities explicitly |
| Printing full file contents in errors | Privacy leak | Report the field or row problem |
| Loading real private exports in lessons | Sensitive data exposure | Use fictional sample files |

## 💡 Reminder

Validate CSV before display. A table should not make bad rows look trustworthy.

## 🧼 Clean-Code Lens

- Keep parsing functions small.
- Use clear error messages that do not reveal unnecessary file contents.
- Keep path handling with `pathlib.Path`.
- Keep CSV loading separate from Tkinter.
- Use fictional records that teach the shape without exposing real inventory.

## 🧪 Practice Tasks

1. Add a `location` column to the sample CSV.
2. Validate that location is not blank.
3. Add a row with a negative quantity and observe the error.
4. Change `load_inventory()` so it skips blank trailing rows.
5. Explain why `newline=""` belongs in CSV file opening.

## ✅ Knowledge Check

1. Why is `csv.DictReader` better than splitting a line by comma?
2. What does the required-column check protect against?
3. Why should quantities become integers before filtering?
4. What privacy problem can error messages create?
5. Why should CSV loading stay outside the GUI class?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: header, sample rows, dataclass field
END

TASK 2
BEGIN
  CONSIDER: strip, blank check, ValueError
END

TASK 3
BEGIN
  CONSIDER: parse_positive_int, negative branch, user-safe message
END

TASK 4
BEGIN
  CONSIDER: all values blank, continue, keep valid rows
END

TASK 5
BEGIN
  CONSIDER: csv module newline handling, Windows line endings
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: quoted fields, headers, numeric comparison, privacy-safe errors, testability
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- CSV is common because spreadsheets and small tools can exchange it easily.
- `csv.DictReader` lets code use column names instead of fragile indexes.
- File loading should validate shape and values before the GUI displays rows.
- Error messages should be helpful without exposing unnecessary data.
- This lesson prepares you to filter loaded records into useful views.
