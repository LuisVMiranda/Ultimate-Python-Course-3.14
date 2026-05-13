# 04 - Creating Folders, Copying, and Moving Safely

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create destination folders only when needed.
- Apply a move plan after an explicit approval flag.
- Explain the difference between preview and side effects.
- Use standard-library file operations instead of shell commands.
- Test that dry-run mode leaves files untouched.

## 🧠 Layman Explanation

Preview mode is looking at the moving plan on paper. Apply mode is actually picking up the boxes.

Because apply mode changes the filesystem, it deserves stricter rules: create only the folders needed, avoid overwrites, move only files from the approved plan, and report exactly what happened.

> Key mental model: apply mode should be a controlled replay of the dry-run plan.

## 🌍 Why This Matters

Real teams often ask for automation that changes shared folders. A script that silently creates folders or moves files can confuse coworkers. A script that reports each applied change can be reviewed and trusted.

| Action | Safe Habit |
|---|---|
| Create folders | Use `mkdir(parents=True, exist_ok=True)` for specific destinations |
| Move files | Move only files from a previously built plan |
| Copy files | Preserve metadata when needed and report the result |
| Delete files | Avoid in beginner organizers unless there is a separate recovery policy |
| Shell commands | Prefer Python APIs such as `pathlib` and `shutil` |

## 📚 Concept Walkthrough

Python 3.14 gives `pathlib.Path` high-level path methods, and `shutil` remains common for file operations in existing codebases. This lesson uses `Path.rename()` for moves inside the same disposable workspace because the behavior is simple to test.

For production tools, document the exact behavior you choose:

| Choice | Tradeoff |
|---|---|
| Move | Removes file from source after success |
| Copy | Leaves original in source |
| Rename | Simple move on the filesystem |
| `shutil.move()` | Familiar cross-version high-level helper |
| `Path.move()` | Python 3.14 path-oriented helper |

## 💻 Code Example

This example applies a plan only when `apply=True`.

```python
from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


@dataclass(frozen=True)
class ApplyResult:
    moved: int
    skipped: int
    dry_run: bool


def apply_move_plan(plan: list[PlannedMove], *, apply: bool) -> ApplyResult:
    if not apply:
        return ApplyResult(moved=0, skipped=len(plan), dry_run=True)

    moved = 0
    skipped = 0
    for move in plan:
        if not move.source.exists() or not move.source.is_file():
            skipped += 1
            continue
        if move.destination.exists():
            skipped += 1
            continue

        move.destination.parent.mkdir(parents=True, exist_ok=True)
        move.source.rename(move.destination)
        moved += 1

    return ApplyResult(moved=moved, skipped=skipped, dry_run=False)


class ApplyPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l04"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "incoming"
        self.output = self.workspace / "organized"
        self.source.mkdir(parents=True)
        (self.source / "invoice.pdf").write_text("invoice", encoding="utf-8")
        self.plan = [
            PlannedMove(
                source=self.source / "invoice.pdf",
                destination=self.output / "documents" / "invoice.pdf",
                category="documents",
            )
        ]

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_dry_run_does_not_create_destination(self) -> None:
        result = apply_move_plan(self.plan, apply=False)
        self.assertTrue(result.dry_run)
        self.assertTrue((self.source / "invoice.pdf").exists())
        self.assertFalse((self.output / "documents" / "invoice.pdf").exists())

    def test_apply_moves_file_and_creates_folder(self) -> None:
        result = apply_move_plan(self.plan, apply=True)
        self.assertFalse(result.dry_run)
        self.assertEqual(1, result.moved)
        self.assertFalse((self.source / "invoice.pdf").exists())
        self.assertTrue((self.output / "documents" / "invoice.pdf").exists())

    def test_apply_skips_existing_destination(self) -> None:
        destination = self.output / "documents" / "invoice.pdf"
        destination.parent.mkdir(parents=True)
        destination.write_text("existing", encoding="utf-8")
        result = apply_move_plan(self.plan, apply=True)
        self.assertEqual(0, result.moved)
        self.assertEqual(1, result.skipped)
        self.assertTrue((self.source / "invoice.pdf").exists())


if __name__ == "__main__":
    unittest.main()
```

The example intentionally skips existing destinations. The previous lesson showed how to create unique names before apply mode. Both choices are valid when they are documented and tested.

## ⚠️ Common Mistakes

- Creating a broad output folder tree before the plan is known.
- Moving files in dry-run mode because the apply flag is checked too late.
- Using shell commands such as `move`, `mv`, `copy`, or `cp` from Python when standard-library APIs are enough.
- Deleting source files manually after a copy without a recovery policy.
- Ignoring skipped files instead of reporting them.
- Catching every exception and pretending the run succeeded.

## 💡 Reminder

Apply mode is not a different script. It is the same plan with side effects turned on.

## 🧼 Clean-Code Lens

- Put the apply flag at the edge of the side-effect function.
- Return a result object instead of only printing.
- Create only the destination parent folder that a file needs.
- Skip suspicious or missing sources instead of guessing.
- Keep deletion out of beginner automation unless the lesson is specifically about recovery.

## 🧪 Practice Tasks

1. Change the function so it records skipped file names.
2. Add a copy mode that keeps the original file in the source folder.
3. Add a test for a missing source file.
4. Add a test where the destination parent already exists.
5. Write a preview message that says exactly how many files would move.

## ✅ Knowledge Check

1. Why should apply mode receive an explicit flag?
2. Why should dry-run mode avoid creating destination folders?
3. Why are Python filesystem APIs usually preferred over shell commands here?
4. What should the script do when the destination already exists?
5. Why is a result object useful after apply mode?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: explicit approval, no side effects, standard library APIs, skip or unique name, reportable result
END

PRACTICE
BEGIN
  EXTEND: skipped list, copy mode, missing source test, existing parent test, count preview
  WATCH: dry run must not move or create files
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Apply mode deserves explicit approval.
- Destination folders should be created only for planned moves.
- Dry-run behavior must be tested.
- Standard-library file APIs are safer than shelling out for beginner automation.
- Skipped work should be visible, not silent.

