# 01 - Filesystem Automation Mindset

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why file automation must be careful by default.
- Distinguish inspection, planning, and applying changes.
- Build a simple file inventory without moving anything.
- Identify safety risks in beginner filesystem scripts.
- Prepare for a dry-run-first automation workflow.

## 🧠 Layman Explanation

Automating files is like hiring a very fast assistant to clean a desk. If the assistant understands the rules, the desk becomes organized quickly. If the assistant guesses, important documents can disappear quickly.

Python can inspect, copy, move, rename, and delete files. The professional habit is to make Python **look first**, **write down the plan**, and **change files only after approval**.

> Key mental model: a safe automation script behaves like a checklist, not like a surprise.

## 🌍 Why This Matters

File automation appears in office reporting, data cleanup, QA evidence collection, invoice processing, photo organization, backups, and developer tooling. A useful script may save hours every week.

The same script can also create risk:

| Risk | Everyday Example | Professional Habit |
|---|---|---|
| Wrong folder | The user points at a real client folder instead of a sample folder | Print the chosen folder before doing work |
| Hidden change | The script moves files before showing the plan | Default to dry-run mode |
| Overwrite | Two files share the same name | Generate unique destination names |
| Privacy leak | The script prints private filenames into shared logs | Keep reports local and avoid unnecessary full paths |
| Hard-to-test logic | The script mixes scanning, printing, and moving | Split inspection, planning, and applying |

## 📚 Concept Walkthrough

| Phase | Question It Answers | Should It Change Files? |
|---|---|---|
| Inspect | What files are present? | No |
| Plan | What would happen to each file? | No |
| Preview | Can the user understand the planned changes? | No |
| Apply | Did the user explicitly approve the changes? | Yes, carefully |
| Report | What happened? | Only writes a controlled report |

This separation keeps automation understandable. It also makes the important parts testable.

## 💻 Code Example

The first script only builds an inventory. It does not move, copy, rename, or delete anything.

```python
from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileInventoryItem:
    name: str
    suffix: str
    size_bytes: int


def inventory_folder(folder: Path) -> list[FileInventoryItem]:
    if not folder.exists():
        raise FileNotFoundError(f"Folder does not exist: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Expected a folder: {folder}")

    items: list[FileInventoryItem] = []
    for path in sorted(folder.iterdir(), key=lambda item: item.name.lower()):
        if path.is_file():
            items.append(
                FileInventoryItem(
                    name=path.name,
                    suffix=path.suffix.lower() or "[none]",
                    size_bytes=path.stat().st_size,
                )
            )
    return items


def format_inventory(items: list[FileInventoryItem]) -> str:
    if not items:
        return "No files found."

    lines = ["Name | Type | Size", "--- | --- | ---:"]
    for item in items:
        lines.append(f"{item.name} | {item.suffix} | {item.size_bytes}")
    return "\n".join(lines)


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l01"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        (self.workspace / "report.PDF").write_text("monthly report", encoding="utf-8")
        (self.workspace / "notes.txt").write_text("remember this", encoding="utf-8")
        (self.workspace / "archive").mkdir()

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_inventory_lists_only_files(self) -> None:
        items = inventory_folder(self.workspace)
        self.assertEqual(["notes.txt", "report.PDF"], [item.name for item in items])
        self.assertEqual([".txt", ".pdf"], [item.suffix for item in items])

    def test_format_inventory_is_readable(self) -> None:
        table = format_inventory(inventory_folder(self.workspace))
        self.assertIn("Name | Type | Size", table)
        self.assertIn("report.PDF | .pdf", table)


if __name__ == "__main__":
    unittest.main()
```

The code uses `Path` objects, validates the folder, ignores subfolders, and returns structured data. That is the foundation for safe automation.

## ⚠️ Common Mistakes

- Starting with `move`, `rename`, or `delete` before writing an inventory.
- Testing on a real Downloads folder instead of a small sample folder.
- Treating every path as safe just because it exists.
- Hiding errors with `except Exception: pass`.
- Printing full private paths into a report that may be shared.
- Mixing user prompts, file scanning, and file changes in one large function.

## 💡 Reminder

Inspecting files is not wasted work. It is how you prove the script understands the situation before it changes anything.

## 🧼 Clean-Code Lens

- Use data classes for structured file facts.
- Keep inventory logic separate from display formatting.
- Sort output so test results and reports are stable.
- Validate paths before scanning.
- Avoid changing files inside functions named like `list`, `inventory`, or `preview`.

## 🧪 Practice Tasks

1. Add the file's parent folder name to `FileInventoryItem`.
2. Change `format_inventory()` so files with no extension display `no extension`.
3. Add a test for an empty folder.
4. Add a function that counts files by suffix.
5. Write a short warning message that would appear before apply mode in a future script.

## ✅ Knowledge Check

1. Why should a file automation script inspect before changing files?
2. What is the difference between planning and applying?
3. Why does the example skip folders?
4. Why is stable sorting useful in automation output?
5. What privacy issue can happen when printing full file paths?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: dry run, user approval, file versus folder, repeatable reports, private path names
END

PRACTICE
BEGIN
  EXTEND: dataclass field, display fallback, empty folder test, suffix counting, warning text
  WATCH: no moving or deleting inside inventory functions
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Tutorial: Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Filesystem automation should start with inspection.
- Dry-run-first design protects real work.
- Structured inventory data is easier to test than printed text.
- Small functions make safety rules visible.
- Privacy matters even when a script only prints filenames.

