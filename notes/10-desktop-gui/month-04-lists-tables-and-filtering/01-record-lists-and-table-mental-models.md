# 01 - Record Lists and Table Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a desktop table in everyday language.
- Model an inventory row with a dataclass.
- Convert records into display-friendly row values.
- Identify why table views should not own business rules.
- Keep sample table data fictional and safe for screenshots.

## 🧠 Layman Explanation

A table is a neat shelf for many small records. Each row is one thing, and each column is one fact about that thing. In a desktop app, the table widget is only the shelf. The real records should still live in ordinary Python objects that can be tested without the shelf.

An inventory viewer might show labels, cables, notebooks, or repair kits. Each item has a name, category, quantity, and reorder level. The table helps the user scan those facts quickly.

> Mental model: records are the inventory cards; the table is the display rack that helps people read them.

## 🌍 Why This Matters

Desktop tools often exist because workers need to inspect local data quickly: parts lists, lab samples, service tickets, schedule rows, or small CSV exports. A useful app lets the user sort, search, and filter without changing the underlying records accidentally.

Professional GUI code keeps a boundary between data and presentation. The data model answers questions like "is this item low stock?" The table widget answers questions like "where should this value appear on screen?"

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Inventory Example |
|---|---|---|
| Record | One structured item | One row for "Printer labels" |
| Field | One fact inside a record | `quantity` |
| Table view | A screen arrangement of records | Columns for item, category, stock |
| Derived value | A display value calculated from data | "LOW" when quantity is under reorder level |
| Source list | The original records | All loaded inventory items |

## 💻 Code Example

Save this as `inventory_rows_demo.py`.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level

    def table_row(self) -> tuple[str, str, str, str, str]:
        status = "LOW" if self.needs_reorder() else "OK"
        return (
            self.sku,
            self.name,
            self.category,
            str(self.quantity),
            status,
        )


def summarize(items: list[InventoryItem]) -> str:
    rows = ["SKU | Name | Category | Quantity | Status"]
    for item in items:
        rows.append(" | ".join(item.table_row()))
    return "\n".join(rows)


def main() -> None:
    items = [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
    ]
    print(summarize(items))


if __name__ == "__main__":
    main()
```

Notice that this example does not create a window. The table-shaped logic can be reviewed, tested, and improved before a GUI exists.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Storing row facts only inside the widget | Data becomes hard to test | Keep records in Python objects |
| Using list indexes everywhere | Columns become easy to mix up | Use named dataclass fields |
| Mutating records while displaying them | Filters can damage source data | Build separate view lists |
| Showing real workplace inventory | Privacy and operational risk | Use fictional sample rows |
| Hiding status rules in GUI callbacks | Rules become hard to reuse | Put derived rules on the model |

## 💡 Reminder

Build the records first. A table widget should display trusted records, not invent them.

## 🧼 Clean-Code Lens

- Use a dataclass for row-shaped data.
- Keep derived values small and named.
- Return display rows as strings only at the presentation boundary.
- Avoid global lists that any callback can change.
- Keep fictional sample data small enough to inspect.

## 🧪 Practice Tasks

1. Add a `location` field to `InventoryItem`.
2. Include location in `table_row()`.
3. Change the status text to `"REORDER"` and `"ENOUGH"`.
4. Add a function that counts how many items need reorder.
5. Explain why the GUI should not be the only place that knows reorder rules.

## ✅ Knowledge Check

1. What is the difference between a record and a table view?
2. Why does `needs_reorder()` belong near the data model?
3. What does `table_row()` prepare for the GUI?
4. Why should sample inventory data be fictional?
5. What can go wrong if a filter mutates the original list?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, constructor calls, table_row order
END

TASK 2
BEGIN
  CONSIDER: tuple of strings, display column, stable ordering
END

TASK 3
BEGIN
  CONSIDER: needs_reorder result, clear status language
END

TASK 4
BEGIN
  CONSIDER: sum, generator expression, item.needs_reorder
END

TASK 5
BEGIN
  CONSIDER: testability, reuse, separation between model and widget
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: source data, presentation, derived status, privacy, mutation risk
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Treeview](https://tkdocs.com/tutorial/tree.html)

## 🧭 Takeaways

- Desktop tables should display records that already make sense.
- Dataclasses make row-shaped data easier to read and test.
- Derived table values should be explicit and predictable.
- Fictional data protects privacy and avoids leaking workplace details.
- This lesson prepares you to load real-looking rows from a local CSV file.
