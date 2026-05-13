# 06 - Local Inventory Viewer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small Tkinter inventory viewer from tested table logic.
- Load fictional inventory records from a local CSV file.
- Search, filter, and sort records for display.
- Render the current view in a `ttk.Treeview`.
- Run a demo and tests without opening the GUI.
- Launch the desktop app only with an explicit `--show` flag.

## 🧠 Layman Explanation

This capstone is a small stockroom viewer. The app reads a local CSV file, turns each row into an inventory record, and lets the user narrow the table by search text, category, or low-stock status.

The professional part is the separation. CSV loading validates rows. Filtering creates a view. Tkinter displays that view. Tests prove the data behavior before anyone opens the window.

> Mental model: the CSV is the stockroom ledger, the filter is the question, and the Treeview is the answer on screen.

## 🌍 Why This Matters

Local table viewers are useful in many jobs. A support team may inspect asset exports, a lab may review supplies, and an operations worker may check reorder needs before placing a request.

This capstone stays deliberately safe. It uses fictional data, local files, no network calls, no shell commands, no secrets, and no hidden system folders. Real inventory tools need access control, audit logs, backups, and privacy review before handling sensitive operational data.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| Data model | Represent and validate one row | `InventoryItem` |
| Loader | Read CSV into records | `InventoryStore.load_csv()` |
| View function | Search, filter, and sort | `filter_inventory()` |
| GUI class | Build controls and table | `InventoryViewerApp` |
| CLI entry point | Choose demo, tests, or GUI | default, `--test`, `--show` |

## 💻 Complete Capstone

Save this as `inventory_viewer.py`.

```python
import argparse
import csv
import tkinter as tk
import unittest
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk


REQUIRED_COLUMNS = {"sku", "name", "category", "quantity", "reorder_level"}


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
        if not self.name.strip():
            raise ValueError("Name is required.")
        if not self.category.strip():
            raise ValueError("Category is required.")
        if self.quantity < 0 or self.reorder_level < 0:
            raise ValueError("Quantities cannot be negative.")

    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level

    def row_values(self) -> tuple[str, str, str, str, str, str]:
        status = "LOW" if self.needs_reorder() else "OK"
        return (
            self.sku,
            self.name,
            self.category,
            str(self.quantity),
            str(self.reorder_level),
            status,
        )


def parse_non_negative_int(value: str, field_name: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a whole number.") from exc
    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return number


def item_from_row(row: dict[str, str]) -> InventoryItem:
    return InventoryItem(
        sku=row["sku"].strip(),
        name=row["name"].strip(),
        category=row["category"].strip(),
        quantity=parse_non_negative_int(row["quantity"].strip(), "quantity"),
        reorder_level=parse_non_negative_int(row["reorder_level"].strip(), "reorder level"),
    )


def matches_search(item: InventoryItem, search_text: str) -> bool:
    query = search_text.strip().casefold()
    if not query:
        return True
    return query in f"{item.sku} {item.name} {item.category}".casefold()


def filter_inventory(
    items: list[InventoryItem],
    search_text: str = "",
    category: str = "All",
    low_stock_only: bool = False,
) -> list[InventoryItem]:
    view: list[InventoryItem] = []
    for item in items:
        if category != "All" and item.category != category:
            continue
        if low_stock_only and not item.needs_reorder():
            continue
        if not matches_search(item, search_text):
            continue
        view.append(item)
    return sorted(view, key=lambda item: (not item.needs_reorder(), item.category, item.name))


class InventoryStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.items: list[InventoryItem] = []

    def load_csv(self) -> list[InventoryItem]:
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            headers = set(reader.fieldnames or [])
            missing = REQUIRED_COLUMNS - headers
            if missing:
                raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}.")
            self.items = [item_from_row(row) for row in reader if any((value or "").strip() for value in row.values())]
        return list(self.items)

    def categories(self) -> list[str]:
        return ["All", *sorted({item.category for item in self.items})]


class InventoryViewerApp:
    def __init__(self, root: tk.Tk, store: InventoryStore) -> None:
        self.store = store
        self.search_text = tk.StringVar()
        self.category_text = tk.StringVar(value="All")
        self.low_stock_only = tk.BooleanVar(value=False)
        self.status_text = tk.StringVar(value="Load inventory to begin.")

        root.title("Local Inventory Viewer")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        self.build_controls(root)
        self.build_table(root)
        self.load_items()

    def build_controls(self, parent: tk.Tk) -> None:
        controls = ttk.Frame(parent, padding=12)
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(1, weight=1)

        ttk.Label(controls, text="Search").grid(row=0, column=0, sticky="w", padx=(0, 8))
        search_entry = ttk.Entry(controls, textvariable=self.search_text)
        search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        search_entry.bind("<KeyRelease>", lambda event: self.refresh_table())

        ttk.Label(controls, text="Category").grid(row=0, column=2, sticky="w", padx=(0, 8))
        self.category_box = ttk.Combobox(controls, textvariable=self.category_text, state="readonly", width=16)
        self.category_box.grid(row=0, column=3, sticky="ew", padx=(0, 8))
        self.category_box.bind("<<ComboboxSelected>>", lambda event: self.refresh_table())

        ttk.Checkbutton(
            controls,
            text="Low stock only",
            variable=self.low_stock_only,
            command=self.refresh_table,
        ).grid(row=0, column=4, sticky="w")

    def build_table(self, parent: tk.Tk) -> None:
        frame = ttk.Frame(parent, padding=(12, 0, 12, 12))
        frame.grid(row=1, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("sku", "name", "category", "quantity", "reorder", "status")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", height=12)
        self.table.grid(row=0, column=0, sticky="nsew")

        headings = {
            "sku": "SKU",
            "name": "Name",
            "category": "Category",
            "quantity": "Quantity",
            "reorder": "Reorder At",
            "status": "Status",
        }
        for column, label in headings.items():
            self.table.heading(column, text=label)
            self.table.column(column, width=115, anchor="w")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        ttk.Label(parent, textvariable=self.status_text, padding=(12, 0, 12, 12)).grid(row=2, column=0, sticky="w")

    def load_items(self) -> None:
        try:
            self.store.load_csv()
        except (OSError, ValueError) as exc:
            self.status_text.set(str(exc))
            return
        self.category_box.configure(values=self.store.categories())
        self.refresh_table()

    def refresh_table(self) -> None:
        for row_id in self.table.get_children():
            self.table.delete(row_id)
        view = filter_inventory(
            self.store.items,
            search_text=self.search_text.get(),
            category=self.category_text.get(),
            low_stock_only=self.low_stock_only.get(),
        )
        for item in view:
            self.table.insert("", tk.END, values=item.row_values())
        self.status_text.set(f"Showing {len(view)} of {len(self.store.items)} items.")


def write_sample_inventory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        ("sku", "name", "category", "quantity", "reorder_level"),
        ("LAB-001", "Printer labels", "Supplies", "8", "10"),
        ("OPS-014", "USB-C cable", "Equipment", "15", "5"),
        ("LAB-009", "Nitrile gloves", "Supplies", "4", "12"),
        ("ADM-021", "Visitor badges", "Front Desk", "30", "10"),
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerows(rows)


class InventoryViewerTests(unittest.TestCase):
    def test_low_stock_includes_equal_boundary(self) -> None:
        item = InventoryItem("LAB-001", "Printer labels", "Supplies", 10, 10)
        self.assertTrue(item.needs_reorder())

    def test_negative_quantity_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            InventoryItem("BAD-001", "Bad row", "Supplies", -1, 5)

    def test_filter_search_and_category(self) -> None:
        items = [
            InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
            InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        ]
        view = filter_inventory(items, search_text="label", category="Supplies")
        self.assertEqual([item.sku for item in view], ["LAB-001"])

    def test_filter_low_stock_only(self) -> None:
        items = [
            InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
            InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
        ]
        self.assertEqual([item.sku for item in filter_inventory(items, low_stock_only=True)], ["LAB-001"])

    def test_csv_round_trip_loads_sample_rows(self) -> None:
        path = Path(".generated-inventory-viewer-tests") / "sample.csv"
        write_sample_inventory(path)
        store = InventoryStore(path)
        self.assertEqual(len(store.load_csv()), 4)
        self.assertEqual(store.categories(), ["All", "Equipment", "Front Desk", "Supplies"])


def run_demo(path: Path) -> None:
    write_sample_inventory(path)
    store = InventoryStore(path)
    items = store.load_csv()
    view = filter_inventory(items, low_stock_only=True)
    print(f"Loaded {len(items)} fictional items from {path}.")
    print("Low-stock view:")
    for item in view:
        print(" | ".join(item.row_values()))


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(InventoryViewerTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop GUI")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    parser.add_argument("--data", type=Path, default=Path(".generated-desktop-gui-month04") / "inventory.csv")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo(args.data)
        return

    if not args.data.exists():
        write_sample_inventory(args.data)
    root = tk.Tk()
    InventoryViewerApp(root, InventoryStore(args.data))
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧪 Verification Workflow

| Command | What It Proves | Window Opens? |
|---|---|---|
| `python inventory_viewer.py` | Demo path writes fictional CSV and prints low-stock rows | No |
| `python inventory_viewer.py --test` | Model, filters, and CSV loader tests pass | No |
| `python inventory_viewer.py --show` | GUI launches for manual inspection | Yes |
| `python inventory_viewer.py --data practice-inventory.csv --show` | User can choose a visible local CSV file | Yes |

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Loading CSV inside every filter callback | UI feels slow and file errors repeat | Load once, filter in memory |
| Saving filtered rows over the source file | Data loss | Treat filters as display-only views |
| Using real stockroom data in demos | Privacy or operational leak | Keep examples fictional |
| Opening GUI during tests | Automated checks can hang | Keep `--test` window-free |
| Trusting CSV headers blindly | Wrong file appears valid | Verify required columns |

## 💡 Reminder

The inventory viewer is useful because it is boring in the right places: local data, clear validation, predictable filters, and explicit launch modes.

## 🧼 Clean-Code Lens

- Keep `InventoryItem` responsible for row-level rules.
- Keep `InventoryStore` responsible for CSV loading.
- Keep `filter_inventory()` free of widgets.
- Keep `InventoryViewerApp` responsible for controls and refresh behavior.
- Keep generated sample data inside visible workspace-local folders.

## 🧪 Practice Tasks

1. Add a `location` column to the CSV, model, filters, and table.
2. Add a "Reload CSV" button that reports errors without closing the app.
3. Add a test for missing required CSV columns.
4. Add a manual checklist for resizing the window and using each filter.
5. Write a short privacy note explaining what would change before using real inventory data.

## ✅ Knowledge Check

1. Why does the capstone load CSV before filtering?
2. Which parts can be tested without opening a window?
3. Why does `filter_inventory()` return a new list?
4. What does `ttk.Treeview` handle in this design?
5. What safeguards would a real inventory tool need beyond this lesson?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: REQUIRED_COLUMNS, dataclass, item_from_row, row_values, table headings
END

TASK 2
BEGIN
  CONSIDER: button command, store.load_csv, category refresh, status_text
END

TASK 3
BEGIN
  CONSIDER: generated CSV with missing header, assertRaises, user-safe error
END

TASK 4
BEGIN
  CONSIDER: --show, resize, search, category, low-stock checkbox, scrollbar
END

TASK 5
BEGIN
  CONSIDER: access control, backups, audit logs, privacy review, real identifiers
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: load once, pure logic tests, reversible view, table display, security and privacy controls
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Treeview](https://tkdocs.com/tutorial/tree.html)

## 🧭 Takeaways

- A useful desktop table app is mostly tested Python logic plus a clear GUI shell.
- CSV loading needs validation before display.
- Filters should create reversible views, not mutate source records.
- `ttk.Treeview` is appropriate for beginner table displays when launch is explicit.
- This capstone prepares learners for menus, dialogs, and settings in the next month.
