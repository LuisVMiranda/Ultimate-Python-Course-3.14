# Creating Excel Workbooks With openpyxl

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a small Excel workbook from Python data.
- Add headers, rows, formulas, and simple formatting.
- Save workbooks into a controlled output folder.
- Avoid overwriting existing reports accidentally.
- Explain when XLSX is more useful than CSV.

## 🧠 Layman Explanation

A workbook is a notebook. A worksheet is one page inside that notebook. A cell is one box on a page. Python can fill those boxes for you, but you still need to decide what the workbook is for and where it should be saved.

> Key mental model: generate a workbook as a handoff artifact, not as a hidden database.

## 🌍 Why This Matters

Teams use Excel because it is familiar, reviewable, and easy to share. A Python script can prepare clean workbooks for people who do not want to run Python themselves. This is useful for:

- weekly operations summaries;
- inventory counts;
- finance review sheets;
- QA evidence tables;
- project status dashboards.

Use XLSX when the recipient needs multiple sheets, formulas, formatting, or a file that opens naturally in spreadsheet software. Use CSV when the goal is simple data exchange.

## 📚 Concept Walkthrough

| Excel Idea | Python Tool | Professional Habit |
|---|---|---|
| Workbook | `Workbook()` | Create a fresh output artifact. |
| Worksheet | `workbook.active` or `create_sheet()` | Name sheets clearly. |
| Row | `worksheet.append(...)` | Keep columns in a predictable order. |
| Formula | Cell text beginning with `=` | Make formulas visible and simple. |
| Save | `workbook.save(path)` | Refuse accidental overwrite unless requested. |

## 💻 Code Example

This example creates a weekly operations workbook. It saves into a generated output folder and refuses to overwrite an existing workbook.

```python
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


def build_operations_workbook(rows: list[dict[str, object]]) -> Workbook:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Weekly Summary"

    headers = ["Team", "Tickets Closed", "Hours", "Tickets Per Hour"]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for row_number, row in enumerate(rows, start=2):
        team = str(row["team"])
        tickets = int(row["tickets_closed"])
        hours = float(row["hours"])
        sheet.append([team, tickets, hours, f"=B{row_number}/C{row_number}"])

    sheet.freeze_panes = "A2"
    sheet.column_dimensions["A"].width = 18
    sheet.column_dimensions["B"].width = 16
    sheet.column_dimensions["C"].width = 12
    sheet.column_dimensions["D"].width = 18
    return workbook


def save_new_workbook(workbook: Workbook, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing workbook: {output_path.name}")
    workbook.save(output_path)
    return output_path


if __name__ == "__main__":
    data = [
        {"team": "Support", "tickets_closed": 42, "hours": 21},
        {"team": "Operations", "tickets_closed": 35, "hours": 25},
    ]
    destination = Path("generated-office-output") / "weekly-summary.xlsx"
    saved_path = save_new_workbook(build_operations_workbook(data), destination)

    reopened = load_workbook(saved_path, data_only=False)
    print(reopened["Weekly Summary"]["D2"].value)
```

## ⚠️ Common Mistakes

- Saving to the same path as a manually maintained workbook.
- Hiding important calculations in Python when spreadsheet reviewers expect formulas.
- Using vague sheet names such as `Sheet1`.
- Mixing raw data, calculations, and summary notes without labels.
- Forgetting that spreadsheet formulas may need review by a human stakeholder.

## 💡 Reminder

If the workbook is a handoff file, make the workbook easy to inspect even when the reviewer never sees your Python code.

## 🧼 Clean-Code Lens

- Keep workbook creation separate from saving.
- Keep output paths explicit.
- Use clear headers and stable column order.
- Refuse overwrite by default.
- Add tests that reopen the workbook and inspect important cells.

## 🧪 Practice Tasks

1. Add a second worksheet named `Run Notes`.
2. Add a total row for ticket count and hours.
3. Add a generated timestamp cell without putting it in the file name.
4. Change `save_new_workbook()` so overwrite requires an explicit `allow_overwrite=True`.

## ✅ Knowledge Check

1. What is the difference between a workbook and a worksheet?
2. Why does the example keep `build_operations_workbook()` separate from `save_new_workbook()`?
3. Why is refusing overwrite a good default for office automation?
4. What does the formula in column D calculate?
5. Why should generated workbooks use clear sheet names?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: file container, sheet inside file
END

CHECK 2
BEGIN
  CONSIDER: testability, separation of concerns, side effects
END

CHECK 3
BEGIN
  CONSIDER: manual edits, source protection, review trail
END

CHECK 4
BEGIN
  CONSIDER: tickets closed, hours, productivity ratio
END

CHECK 5
BEGIN
  CONSIDER: reviewer clarity, auditability, less confusion
END
```

## 🔗 Resources

- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [openpyxl official tutorial](https://openpyxl.readthedocs.io/en/3.1/tutorial.html)
- [Official Python 3.14 decimal documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- XLSX is a strong handoff format when humans need spreadsheet features.
- Workbook generation should be predictable and reviewable.
- Refuse overwrite unless the workflow has an explicit replacement policy.

