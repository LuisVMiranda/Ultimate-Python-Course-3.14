# Month 01: Files, Folders, and Safe Path Handling

## 🎯 Month Goal

By the end of this month, learners should be able to build a small filesystem automation tool that scans a folder, classifies files, previews planned changes, avoids unsafe paths, and only moves files when the user explicitly chooses apply mode.

The month builds toward a **dry-run file organizer**. It is intentionally practical because file automation is one of the fastest ways Python becomes useful at work, and one of the easiest places to cause damage if safety habits are missing.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Automation mental models and file inventories | Explain why scripts must inspect before changing files. |
| 2 | `pathlib`, folder scanning, and path validation | Safely accept, resolve, and scan user-selected folders. |
| 3 | Move plans, dry runs, and overwrite handling | Build a testable plan without touching real files. |
| 4 | Apply mode, tests, privacy, and capstone | Ship a dry-run-first organizer with clear safety checks. |

## 📚 Lessons

1. `01-filesystem-automation-mindset.md`
2. `02-pathlib-and-safe-folder-scanning.md`
3. `03-building-dry-run-move-plans.md`
4. `04-creating-folders-copying-and-moving-safely.md`
5. `05-edge-cases-privacy-and-repeatable-runs.md`
6. `06-dry-run-file-organizer-capstone.md`

## 🧪 Capstone

Build a **dry-run file organizer** that can:

- Scan one source folder without recursing into unrelated locations.
- Categorize files by extension.
- Produce a readable preview of planned moves.
- Avoid overwriting existing files by creating unique destination names.
- Skip folders and unsupported special paths.
- Move files only when `apply=True`.
- Test inventory, planning, overwrite handling, dry-run behavior, and apply behavior.

## 🧼 Quality Gates

- The learner can explain why filesystem automation should default to dry-run mode.
- The learner can use `pathlib.Path` for readable, cross-platform path handling.
- The learner can validate source and destination folders before scanning.
- The learner can separate planning logic from side effects.
- The learner can avoid broad destructive behavior such as recursive deletes, blind overwrites, and shell-based file operations.
- The learner can write focused tests using a disposable workspace.

## 🔗 Core References

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)

