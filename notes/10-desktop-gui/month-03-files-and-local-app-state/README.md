# Month 03: Files and Local App State

## 🎯 Month Goal

By the end of this month, learners should be able to explain how a desktop app remembers work between launches, model local app state with ordinary Python objects, read and write small JSON files safely, handle missing or damaged files without crashing, and keep persistence logic testable without opening a GUI window. The month ends with a local notes manager that can run a demo, run deterministic tests, or open the Tkinter interface only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Local state, records, and file-backed apps | Explain what an app needs to remember and why state needs structure. |
| 2 | Paths, folders, and safe write locations | Use `pathlib.Path` to choose predictable local files. |
| 3 | JSON persistence, loading, saving, and recovery | Store notes as simple data while handling missing or invalid files. |
| 4 | Tests, privacy, and capstone polish | Ship a notes manager with testable storage and explicit GUI launch. |

## 📚 Lessons

1. `01-local-state-and-file-backed-apps.md`
2. `02-paths-folders-and-safe-save-locations.md`
3. `03-json-storage-for-small-desktop-tools.md`
4. `04-loading-recovery-and-user-safe-errors.md`
5. `05-testing-file-backed-state-without-a-window.md`
6. `06-notes-manager-capstone.md`

## 🧪 Capstone

Build a **local notes manager** that can:

- Represent notes with a small data model.
- Add and list notes through a tested store.
- Save notes to a local JSON file.
- Load notes from an existing JSON file.
- Recover gracefully from missing files and invalid JSON.
- Run deterministic tests without opening a window.
- Launch the GUI only with an explicit flag such as `--show`.

## 🧼 Quality Gates

- The learner can separate GUI state from persisted app state.
- The learner can explain why file paths, permissions, and overwrite behavior matter.
- The learner can use `pathlib.Path` for readable file operations.
- The learner can store small local records in JSON without using `pickle`.
- The learner can test file-backed behavior with temporary directories.
- The learner can keep local data examples fictional and privacy-aware.

## 🔗 Core References

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Text widget](https://tkdocs.com/tutorial/text.html)
