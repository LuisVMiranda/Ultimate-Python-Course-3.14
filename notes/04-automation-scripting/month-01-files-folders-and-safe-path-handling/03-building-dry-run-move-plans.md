# 03 - Building Dry-Run Move Plans

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Categorize files by extension without moving them.
- Represent planned file changes with a data class.
- Generate unique destination names to reduce overwrite risk.
- Render a dry-run preview for a user.
- Explain why planning code should be pure and testable.

## 🧠 Layman Explanation

A move plan is a packing list. It says, "This file would go here," before anyone picks up the box.

The plan is valuable because you can inspect it, test it, print it, save it, and reject it before any real file changes happen.

> Key mental model: the safest file move is the one you can explain before it happens.

## 🌍 Why This Matters

Automation often fails when the script decides and acts at the same time. A professional script separates those responsibilities.

| Responsibility | Good Function Name | Should Touch Files? |
|---|---|---|
| Choose category | `category_for_file()` | No |
| Choose destination | `destination_for_file()` | No |
| Avoid collision | `unique_destination()` | Reads destination state only |
| Build plan | `build_move_plan()` | No moves |
| Apply plan | `apply_move_plan()` | Yes |

This lets tests focus on important business rules before real side effects enter the picture.

## 📚 Concept Walkthrough

| File Type | Category | Example Destination |
|---|---|---|
| `.pdf`, `.docx`, `.txt` | documents | `organized/documents/report.pdf` |
| `.jpg`, `.jpeg`, `.png` | images | `organized/images/photo.jpg` |
| `.csv`, `.json` | data | `organized/data/export.csv` |
| anything else | other | `organized/other/file.bin` |

Category rules should be simple at first. Complex automation becomes safer when the first version is boring and easy to review.

## 💻 Code Example

This script creates a dry-run move plan and tests that existing destination files receive unique names.

```python
from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


CATEGORY_BY_SUFFIX = {
    ".csv": "data",
    ".json": "data",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".pdf": "documents",
    ".txt": "documents",
}


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


def category_for_file(path: Path) -> str:
    return CATEGORY_BY_SUFFIX.get(path.suffix.lower(), "other")


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    parent = destination.parent
    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while True:
        candidate = parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def plan_one_file(source: Path, output_folder: Path) -> PlannedMove:
    category = category_for_file(source)
    destination = unique_destination(output_folder / category / source.name)
    return PlannedMove(source=source, destination=destination, category=category)


def build_move_plan(source_folder: Path, output_folder: Path) -> list[PlannedMove]:
    files = sorted([path for path in source_folder.iterdir() if path.is_file()], key=lambda item: item.name.lower())
    return [plan_one_file(path, output_folder) for path in files]


def render_dry_run(plan: list[PlannedMove]) -> str:
    if not plan:
        return "No files would be moved."

    lines = ["DRY RUN - no files moved"]
    for move in plan:
        lines.append(f"{move.category}: {move.source.name} -> {move.destination}")
    return "\n".join(lines)


class MovePlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l03"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "incoming"
        self.output = self.workspace / "organized"
        self.source.mkdir(parents=True)
        (self.output / "documents").mkdir(parents=True)
        (self.source / "Report.PDF").write_text("new report", encoding="utf-8")
        (self.source / "events.csv").write_text("id,status\n1,open\n", encoding="utf-8")
        (self.output / "documents" / "Report.PDF").write_text("existing report", encoding="utf-8")

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_plan_categorizes_files(self) -> None:
        plan = build_move_plan(self.source, self.output)
        self.assertEqual(["data", "documents"], [move.category for move in plan])

    def test_existing_destination_gets_unique_name(self) -> None:
        plan = build_move_plan(self.source, self.output)
        report_move = next(move for move in plan if move.source.name == "Report.PDF")
        self.assertEqual("Report-1.PDF", report_move.destination.name)

    def test_dry_run_text_does_not_move_files(self) -> None:
        plan = build_move_plan(self.source, self.output)
        preview = render_dry_run(plan)
        self.assertIn("DRY RUN", preview)
        self.assertTrue((self.source / "Report.PDF").exists())


if __name__ == "__main__":
    unittest.main()
```

This code still has a known limitation: another process could create the same destination after `unique_destination()` checks it. That is called a time-of-check/time-of-use race. For beginner automation, the first win is avoiding intentional blind overwrites. Later performance and concurrency lessons can teach stronger locking or atomic patterns.

## ⚠️ Common Mistakes

- Calling the move operation inside `category_for_file()`.
- Generating destination names by string slicing instead of using `Path.stem` and `Path.suffix`.
- Forgetting that suffix matching should usually be case-insensitive.
- Treating overwrite checks as perfect protection against concurrent changes.
- Printing a preview that omits the destination path.
- Making the dry run and apply mode use different planning logic.

## 💡 Reminder

A dry run should use the same plan that apply mode will use. Otherwise the preview is not trustworthy.

## 🧼 Clean-Code Lens

- Keep category mappings near the planning code.
- Use immutable data classes for planned changes.
- Return a list of plans instead of printing inside the planner.
- Sort scanned files for stable output.
- Name functions by what they do: `plan`, `render`, and `apply` should not be mixed.

## 🧪 Practice Tasks

1. Add categories for audio, video, and archive files.
2. Add a `reason` field to `PlannedMove` explaining why the category was selected.
3. Save the dry-run preview to a local text file.
4. Add a test for a file with no extension.
5. Add a warning when the plan contains more than 100 files.

## ✅ Knowledge Check

1. Why should a move plan be created before apply mode?
2. What does `unique_destination()` reduce?
3. Why is `Path.suffix.lower()` useful?
4. Why should dry run and apply mode share the same plan?
5. What race-condition limitation remains in the example?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: preview, overwrite reduction, case-insensitive categories, same plan, time-of-check gap
END

PRACTICE
BEGIN
  EXTEND: mapping, reason field, preview file, no-extension test, large-plan warning
  WATCH: no file moving inside planning functions
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Move plans make automation reviewable.
- Dry-run previews protect users from surprises.
- Unique destination names reduce overwrite mistakes.
- Planning code should be easy to test.
- Race-condition limits should be named honestly.

