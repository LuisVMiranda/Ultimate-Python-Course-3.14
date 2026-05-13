# Month 04: Lists, Tables, and Filtering

## 🎯 Month Goal

By the end of this month, learners should be able to turn local records into a desktop-friendly table model, load fictional inventory data from CSV, filter records without damaging the original list, display rows with `ttk.Treeview`, and test the table logic without opening a GUI window. The month ends with a local inventory viewer that can run a demo, run deterministic tests, or open the Tkinter interface only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Records, rows, and table mental models | Explain how a list of records becomes a table. |
| 2 | Local CSV loading and validation | Read fictional inventory rows safely with `csv.DictReader`. |
| 3 | Searching, filtering, and sorted views | Build predictable filters without mutating source data. |
| 4 | Treeview presentation, tests, and capstone | Display records in a desktop table and verify the logic. |

## 📚 Lessons

1. `01-record-lists-and-table-mental-models.md`
2. `02-loading-local-csv-inventory-data.md`
3. `03-searching-filtering-and-sorted-views.md`
4. `04-showing-records-with-ttk-treeview.md`
5. `05-testing-table-and-filter-logic.md`
6. `06-local-inventory-viewer-capstone.md`

## 🧪 Capstone

Build a **local inventory viewer** that can:

- Represent inventory rows with a small data model.
- Load fictional inventory records from a local CSV file.
- Validate names, categories, quantities, and reorder levels.
- Filter by search text, category, and low-stock status.
- Sort records for stable display.
- Render rows in a `ttk.Treeview` only when launched with `--show`.
- Run deterministic tests without opening a window.

## 🧼 Quality Gates

- The learner can explain why a table is a view of records, not the records themselves.
- The learner can use `csv.DictReader` with explicit encoding and `newline=""`.
- The learner can keep original data unchanged while building filtered views.
- The learner can separate table-model logic from Tkinter widget code.
- The learner can keep sample inventory data fictional and privacy-safe.
- The learner can avoid long-running work inside GUI callbacks.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Treeview](https://tkdocs.com/tutorial/tree.html)
