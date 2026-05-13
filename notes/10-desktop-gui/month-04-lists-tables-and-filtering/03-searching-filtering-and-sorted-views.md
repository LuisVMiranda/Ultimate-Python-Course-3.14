# 03 - Searching, Filtering, and Sorted Views

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a filtered view in plain language.
- Search inventory records by text.
- Filter records by category and low-stock status.
- Sort display results without mutating the original list.
- Keep filtering fast and predictable for small desktop datasets.

## 🧠 Layman Explanation

Filtering is like asking a table to temporarily show only the rows that matter right now. The original inventory still exists. The view is just a narrowed window into it.

Searching for "label" should not delete cables. Choosing "Supplies" should not rewrite the CSV file. Checking "low stock only" should not change quantities. Good filtering returns a new list for display.

> Mental model: a filter is a spotlight, not an eraser.

## 🌍 Why This Matters

Users open table-based desktop apps because they need to find something quickly. If filtering feels surprising, they may believe data disappeared. If filtering mutates source records, save operations can accidentally lose information.

Professional filtering code is plain Python. The GUI collects search text and options, but ordinary functions decide which records match. That makes the behavior easy to test and safe to reuse.

## 📚 Concept Walkthrough

| Filter | Question | Example |
|---|---|---|
| Search text | Does the row contain this text? | Find `"label"` in name or SKU |
| Category | Does the row belong to this group? | Show only `"Supplies"` |
| Low stock | Does quantity require attention? | `quantity <= reorder_level` |
| Sort order | Which row appears first? | Category, then name |
| View list | What should the table show now? | Matching records only |

## 💻 Code Example

Save this as `inventory_filter_demo.py`.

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


def matches_search(item: InventoryItem, search_text: str) -> bool:
    query = search_text.strip().casefold()
    if not query:
        return True
    searchable = f"{item.sku} {item.name} {item.category}".casefold()
    return query in searchable


def filter_inventory(
    items: list[InventoryItem],
    search_text: str = "",
    category: str = "All",
    low_stock_only: bool = False,
) -> list[InventoryItem]:
    filtered: list[InventoryItem] = []
    for item in items:
        if category != "All" and item.category != category:
            continue
        if low_stock_only and not item.needs_reorder():
            continue
        if not matches_search(item, search_text):
            continue
        filtered.append(item)
    return sorted(filtered, key=lambda item: (item.category, item.name, item.sku))


def main() -> None:
    items = [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        InventoryItem("OPS-002", "Desk labels", "Supplies", 25, 10),
    ]
    for item in filter_inventory(items, search_text="label", category="Supplies"):
        print(f"{item.sku}: {item.name}")
    print(f"Original count still {len(items)}")


if __name__ == "__main__":
    main()
```

The function builds a new list and sorts it for display. It does not edit the source list. That makes the user's current view reversible.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Removing nonmatching items from the source list | Data appears lost | Return a separate filtered list |
| Making search case-sensitive by accident | Users miss expected matches | Use `casefold()` |
| Sorting by display strings only | Numeric or category order surprises | Sort by model fields |
| Filtering inside widget loops only | Hard to test | Filter with plain functions |
| Filtering huge files on every keypress | UI may feel slow | Use bounded datasets or debounce later |

## 💡 Reminder

The user should always be able to clear a filter and see the original records again.

## 🧼 Clean-Code Lens

- Keep one helper for search matching.
- Keep filter options explicit.
- Use `continue` to keep conditions readable.
- Sort the view list, not the source list, unless the user intentionally requested a permanent sort.
- Treat low-stock rules as business logic, not widget styling.

## 🧪 Practice Tasks

1. Add a `location` field and include it in `matches_search()`.
2. Add a filter for exact location.
3. Change sorting so low-stock items appear first.
4. Add a test case for blank search text.
5. Explain when filtering might need a delay or background worker.

## ✅ Knowledge Check

1. Why is a filtered view different from the original list?
2. What does `casefold()` help with?
3. Why should low-stock logic stay outside the GUI widget?
4. Why does the example sort the returned list?
5. What performance risk appears if filtering becomes expensive?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, searchable string, constructor updates
END

TASK 2
BEGIN
  CONSIDER: location option, All behavior, exact comparison
END

TASK 3
BEGIN
  CONSIDER: sort key, not item.needs_reorder, category, name
END

TASK 4
BEGIN
  CONSIDER: empty query, returns all matching category and stock filters
END

TASK 5
BEGIN
  CONSIDER: large files, repeated callbacks, after debounce, worker later
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: reversible view, case-insensitive search, business rule, stable display, responsiveness
END
```

## 🔗 Resources

- [Python 3.14 sorting HOWTO](https://docs.python.org/3.14/howto/sorting.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)

## 🧭 Takeaways

- Filtering should narrow what the user sees without damaging the source records.
- Search should be forgiving enough for real users.
- Sorting makes table output predictable.
- Plain filtering functions are easier to test than widget-only logic.
- This lesson prepares you to connect filtered records to a `ttk.Treeview`.
