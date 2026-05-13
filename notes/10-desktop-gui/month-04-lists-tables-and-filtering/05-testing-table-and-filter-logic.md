# 05 - Testing Table and Filter Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain which table features can be tested without a GUI.
- Write deterministic tests for inventory validation.
- Test search, category, and low-stock filters.
- Check display row formatting before `Treeview` uses it.
- Keep GUI-adjacent tests fast and local.

## 🧠 Layman Explanation

You do not need to open the store window to count the inventory cards. In the same way, you do not need to open a desktop window to test most table logic.

The reliable parts are ordinary Python: parsing rows, checking low stock, filtering lists, sorting records, and preparing display strings. Test those first. Manual GUI inspection can then focus on layout and user flow.

> Mental model: test the table engine before you inspect the dashboard.

## 🌍 Why This Matters

Desktop apps often become hard to maintain because every behavior is trapped behind clicks. Professional teams avoid that by pushing decisions into small functions and classes.

For an inventory viewer, tests should prove that low-stock items are detected, filters return the right records, and display values are stable. That gives confidence before anyone opens the Tkinter interface.

## 📚 Concept Walkthrough

| Test Target | Does It Need a Window? | Example Assertion |
|---|---|---|
| Dataclass validation | No | Blank SKU raises `ValueError` |
| Reorder rule | No | Quantity equal to level is low |
| Search filter | No | `"label"` matches label rows |
| Category filter | No | `"Supplies"` excludes equipment |
| Treeview layout | Usually yes | Manual check for columns and resize |

## 💻 Code Example

Save this as `test_inventory_logic.py`.

```python
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def __post_init__(self) -> None:
        if not self.sku.strip():
            raise ValueError("SKU is required.")
        if self.quantity < 0 or self.reorder_level < 0:
            raise ValueError("Quantities cannot be negative.")

    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level

    def row_values(self) -> tuple[str, str, str, str]:
        status = "LOW" if self.needs_reorder() else "OK"
        return (self.sku, self.name, str(self.quantity), status)


def filter_low_stock(items: list[InventoryItem]) -> list[InventoryItem]:
    return [item for item in items if item.needs_reorder()]


class InventoryLogicTests(unittest.TestCase):
    def test_equal_quantity_and_reorder_level_is_low_stock(self) -> None:
        item = InventoryItem("LAB-001", "Printer labels", "Supplies", 10, 10)
        self.assertTrue(item.needs_reorder())

    def test_negative_quantity_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            InventoryItem("LAB-002", "Broken sample", "Supplies", -1, 5)

    def test_low_stock_filter_keeps_only_matching_items(self) -> None:
        items = [
            InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
            InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        ]
        self.assertEqual([item.sku for item in filter_low_stock(items)], ["LAB-001"])

    def test_row_values_are_display_ready_strings(self) -> None:
        item = InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5)
        self.assertEqual(item.row_values(), ("OPS-014", "USB-C cable", "15", "OK"))


def main() -> None:
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()
```

These tests do not prove that the GUI is beautiful. They prove that the logic behind the GUI is correct enough to trust.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Testing only by clicking | Slow and inconsistent | Test pure logic with `unittest` |
| Opening windows in unit tests | Tests can hang in CI or headless runs | Keep GUI launch manual |
| Testing implementation details | Refactors become painful | Assert behavior and outputs |
| Using random sample data | Tests become flaky | Use fixed fictional rows |
| Ignoring boundary values | Low-stock bugs survive | Test equality and zero cases |

## 💡 Reminder

The more logic you can test without a window, the safer your desktop app becomes.

## 🧼 Clean-Code Lens

- Give tests clear names.
- Keep sample data small and fixed.
- Test edge cases like equality, blanks, and negative values.
- Avoid sleeping or waiting in logic tests.
- Keep manual GUI checks separate from automated tests.

## 🧪 Practice Tasks

1. Add a test for blank SKU rejection.
2. Add a test for quantity `0` with reorder level `0`.
3. Add a category filter function and test it.
4. Add a search filter function and test case-insensitive matching.
5. Write a manual checklist for inspecting the Treeview layout.

## ✅ Knowledge Check

1. Which parts of a table app can usually be tested without a GUI?
2. Why is equality important in the low-stock rule?
3. Why should tests use fixed fictional data?
4. What is the risk of opening windows in automated tests?
5. What should manual GUI inspection focus on after logic tests pass?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: with assertRaises, blank sku, strip behavior
END

TASK 2
BEGIN
  CONSIDER: boundary value, zero equals zero, True
END

TASK 3
BEGIN
  CONSIDER: category parameter, exact match, expected SKU list
END

TASK 4
BEGIN
  CONSIDER: casefold, name or SKU, mixed case query
END

TASK 5
BEGIN
  CONSIDER: --show, columns visible, scrollbar, resize, filter controls
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: validation, filtering, row formatting, boundary, deterministic tests, manual layout review
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)

## 🧭 Takeaways

- Table logic can be tested before a window exists.
- Low-stock rules need boundary tests.
- Display rows should be stable and predictable.
- Automated tests should stay local, deterministic, and window-free.
- This lesson prepares you to combine loading, filtering, display, and tests in the capstone.
