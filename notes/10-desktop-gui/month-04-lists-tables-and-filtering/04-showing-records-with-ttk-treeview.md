# 04 - Showing Records with `ttk.Treeview`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what `ttk.Treeview` provides for table-like desktop views.
- Configure columns and headings for inventory rows.
- Refresh displayed rows from a view list.
- Keep GUI rendering separate from filtering logic.
- Launch a table window only when explicitly requested.

## 🧠 Layman Explanation

`ttk.Treeview` is Tkinter's ready-made widget for showing rows and columns. Even though its name says "tree," it can also act like a table when you give it columns and hide the tree label column.

Think of it as a display case. You choose the labels for each shelf, then place cleaned records into it. If the filter changes, you clear the display case and fill it with the new view.

> Mental model: `Treeview` is the table display; your Python list is still the source of truth.

## 🌍 Why This Matters

Table views are common in internal desktop tools: inventory viewers, import checkers, audit lists, and task trackers. Users expect columns, headings, selection, and scrollbars.

The official `tkinter.ttk` documentation describes `Treeview` as a widget that displays items with a text label and optional data values in columns. For beginner table apps, the clean habit is to keep row preparation in Python functions and let `Treeview` handle only display.

## 📚 Concept Walkthrough

| Treeview Part | Meaning | Inventory Use |
|---|---|---|
| `columns` | Named data columns | SKU, name, category, quantity, status |
| `show="headings"` | Hide the tree label column | Make it look like a normal table |
| `heading()` | Set visible column labels | "Quantity" |
| `insert()` | Add one displayed row | One inventory item |
| `delete()` | Remove displayed rows | Clear before refresh |

## 💻 Code Example

Save this as `treeview_inventory_demo.py`.

```python
import argparse
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def status(self) -> str:
        return "LOW" if self.quantity <= self.reorder_level else "OK"

    def row_values(self) -> tuple[str, str, str, str, str]:
        return (self.sku, self.name, self.category, str(self.quantity), self.status())


def sample_items() -> list[InventoryItem]:
    return [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
    ]


class InventoryTableApp:
    def __init__(self, root: tk.Tk, items: list[InventoryItem]) -> None:
        root.title("Inventory Table Demo")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        columns = ("sku", "name", "category", "quantity", "status")
        self.table = ttk.Treeview(root, columns=columns, show="headings", height=8)
        self.table.grid(row=0, column=0, sticky="nsew")

        headings = {
            "sku": "SKU",
            "name": "Name",
            "category": "Category",
            "quantity": "Quantity",
            "status": "Status",
        }
        for column, label in headings.items():
            self.table.heading(column, text=label)
            self.table.column(column, width=110, anchor="w")

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.refresh(items)

    def refresh(self, items: list[InventoryItem]) -> None:
        for row_id in self.table.get_children():
            self.table.delete(row_id)
        for item in items:
            self.table.insert("", tk.END, values=item.row_values())


def print_demo(items: list[InventoryItem]) -> None:
    for item in items:
        print(" | ".join(item.row_values()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the Tkinter table")
    args = parser.parse_args()
    items = sample_items()

    if not args.show:
        print_demo(items)
        return

    root = tk.Tk()
    InventoryTableApp(root, items)
    root.mainloop()


if __name__ == "__main__":
    main()
```

The default run prints rows. The GUI opens only with `--show`, which keeps automated verification from hanging on a desktop window.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Creating a new Treeview for every filter | Flicker and state confusion | Clear and refresh existing rows |
| Letting the widget calculate status | Hard to test | Use model methods like `status()` |
| Forgetting scrollbars | Rows become hard to inspect | Add a vertical scrollbar |
| Opening windows during tests | Automation can hang | Gate GUI launch behind `--show` |
| Showing too many columns | Users cannot scan | Choose useful fields first |

## 💡 Reminder

`Treeview` should show the current view. It should not own loading, validation, or filtering rules.

## 🧼 Clean-Code Lens

- Keep column names in one place.
- Use a refresh method that receives records.
- Convert model values to strings at the display boundary.
- Avoid slow file reads inside every refresh.
- Keep scrollbars and resizing behavior part of the table setup.

## 🧪 Practice Tasks

1. Add a `location` column to the table.
2. Change the quantity column alignment to center.
3. Add a status column width that is narrower than the name column.
4. Add a `print_demo()` test by checking its prepared row values manually.
5. Explain why `--show` matters for automated checks.

## ✅ Knowledge Check

1. What does `show="headings"` do in this table example?
2. Why does `refresh()` delete existing rows first?
3. Which object owns the low-stock status rule?
4. Why is a scrollbar useful for table views?
5. Why should GUI launch be separate from default execution?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, row_values, columns tuple, headings
END

TASK 2
BEGIN
  CONSIDER: table.column, anchor option, quantity column
END

TASK 3
BEGIN
  CONSIDER: width values, scanability, status text length
END

TASK 4
BEGIN
  CONSIDER: sample_items, row_values, expected tuple strings
END

TASK 5
BEGIN
  CONSIDER: headless automation, mainloop, explicit manual mode
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: hide tree column, replace displayed view, model method, usability, safe tests
END
```

## 🔗 Resources

- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [TkDocs: Treeview](https://tkdocs.com/tutorial/tree.html)

## 🧭 Takeaways

- `ttk.Treeview` can present record lists as desktop tables.
- GUI code should refresh from a prepared list of records.
- The model should own status and display values.
- GUI launch should stay opt-in for reliable verification.
- This lesson prepares you to test table and filter logic without opening a window.
