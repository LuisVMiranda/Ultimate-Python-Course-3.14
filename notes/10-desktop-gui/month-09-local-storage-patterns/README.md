# Month 09: Local Storage Patterns

## 🎯 Month Goal

By the end of this month, learners should be able to store desktop app data in a small local SQLite database, keep SQL access behind a repository layer, validate user input before saving, and test storage behavior without opening a GUI. The learner will treat local persistence as a user-trust feature: data should be easy to find, safe to update, and boringly reliable.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Storage choices and database mental models | Choose between memory, JSON, CSV, and SQLite for a desktop workflow. |
| 2 | Schema design and safe SQL | Create a small SQLite schema with realistic constraints and parameterized queries. |
| 3 | Repository logic and UI views | Keep database operations separate from Tkinter widgets and show records safely. |
| 4 | Tests and capstone | Build and verify a SQLite-backed desktop utility without opening a GUI during tests. |

## 📚 Lessons

1. `01-local-storage-choices-and-sqlite-mental-models.md`
2. `02-designing-a-small-sqlite-schema.md`
3. `03-repository-classes-queries-and-transactions.md`
4. `04-loading-searching-and-refreshing-ui-views.md`
5. `05-testing-sqlite-backed-desktop-logic.md`
6. `06-sqlite-backed-utility-capstone.md`

## 🧪 Capstone

Build a **SQLite-backed desktop task utility** that can:

- Create a workspace-local SQLite database.
- Store fictional task records with status and priority.
- Validate records before insert or update.
- Use parameterized SQL for all user-provided values.
- Search and filter records through repository methods.
- Display rows in a `ttk.Treeview` only when launched with `--show`.
- Run a deterministic demo by default.
- Run storage and workflow tests with `--test`.

## 🧼 Quality Gates

- The learner can explain when SQLite is a better fit than JSON or CSV.
- The learner can design a small schema with clear constraints.
- The learner can use placeholders instead of string-built SQL.
- The learner can keep database code outside the GUI layer.
- The learner can test local database behavior with isolated database files.
- The learner can describe privacy risks around local app data.

## 🔗 Core References

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)
