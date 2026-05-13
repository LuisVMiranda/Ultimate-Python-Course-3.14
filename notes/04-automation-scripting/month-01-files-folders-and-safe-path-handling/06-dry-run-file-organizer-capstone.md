# 06 - Dry-Run File Organizer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a complete dry-run-first file organizer.
- Validate source and destination folders before scanning.
- Categorize files, avoid overwrites, and skip unsupported items.
- Apply planned moves only after explicit approval.
- Test inventory, planning, dry-run behavior, and apply behavior.

## 🧠 Layman Explanation

This capstone combines the month into one small professional tool. It is a folder organizer that says what it would do before it changes anything.

The tool is not impressive because it moves files. It is impressive because it moves files carefully.

> Key mental model: useful automation is not just fast; it is predictable, reversible in thought, and honest about risk.

## 🌍 Why This Matters

Many entry-level automation tasks look like this project: organize evidence files, sort exports, collect reports, prepare attachments, or clean a shared folder. Employers do not only care that the script works once. They care that it is safe, readable, testable, and maintainable.

## 📚 Concept Walkthrough

| Component | Responsibility |
|---|---|
| `OrganizerConfig` | Holds source, destination, and apply mode |
| `PlannedMove` | Represents one proposed file movement |
| `validate_config()` | Checks folders and obvious dangerous layouts |
| `build_plan()` | Decides what would move |
| `apply_plan()` | Performs side effects only in apply mode |
| Tests | Prove both safe preview and real movement |

The project intentionally avoids deleting files. Deletion requires a separate recovery policy, backup plan, and stronger confirmation flow.

## 💻 Code Example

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
class OrganizerConfig:
    source_folder: Path
    destination_folder: Path
    apply: bool = False


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


@dataclass(frozen=True)
class OrganizerResult:
    planned: int
    moved: int
    skipped: int
    dry_run: bool


def is_inside(path: Path, possible_parent: Path) -> bool:
    resolved = path.resolve()
    parent = possible_parent.resolve()
    return resolved == parent or parent in resolved.parents


def validate_config(config: OrganizerConfig) -> None:
    source = config.source_folder
    destination = config.destination_folder

    if not source.exists():
        raise FileNotFoundError(f"Source folder does not exist: {source}")
    if not source.is_dir():
        raise NotADirectoryError(f"Source must be a folder: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must be different folders.")
    if is_inside(destination, source):
        raise ValueError("Destination cannot be inside the source folder for this beginner organizer.")


def category_for_file(path: Path) -> str:
    return CATEGORY_BY_SUFFIX.get(path.suffix.lower(), "other")


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    counter = 1
    while True:
        candidate = destination.with_name(f"{destination.stem}-{counter}{destination.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def build_plan(config: OrganizerConfig) -> list[PlannedMove]:
    validate_config(config)
    files = sorted(
        [
            path
            for path in config.source_folder.iterdir()
            if path.is_file() and not path.name.startswith(".")
        ],
        key=lambda item: item.name.lower(),
    )

    plan: list[PlannedMove] = []
    for source in files:
        category = category_for_file(source)
        destination = unique_destination(config.destination_folder / category / source.name)
        plan.append(PlannedMove(source=source, destination=destination, category=category))
    return plan


def preview_plan(plan: list[PlannedMove]) -> str:
    if not plan:
        return "No files would be moved."

    lines = ["DRY RUN - review before apply mode"]
    for move in plan:
        lines.append(f"{move.category}: {move.source.name} -> {move.destination}")
    return "\n".join(lines)


def apply_plan(plan: list[PlannedMove], *, apply: bool) -> OrganizerResult:
    if not apply:
        return OrganizerResult(planned=len(plan), moved=0, skipped=len(plan), dry_run=True)

    moved = 0
    skipped = 0
    for move in plan:
        if not move.source.exists() or move.destination.exists():
            skipped += 1
            continue
        move.destination.parent.mkdir(parents=True, exist_ok=True)
        move.source.rename(move.destination)
        moved += 1
    return OrganizerResult(planned=len(plan), moved=moved, skipped=skipped, dry_run=False)


def organize_files(config: OrganizerConfig) -> tuple[str, OrganizerResult]:
    plan = build_plan(config)
    preview = preview_plan(plan)
    result = apply_plan(plan, apply=config.apply)
    return preview, result


class DryRunOrganizerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l06"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "incoming"
        self.destination = self.workspace / "organized"
        self.source.mkdir(parents=True)
        (self.source / "budget.CSV").write_text("team,total\nops,10\n", encoding="utf-8")
        (self.source / "receipt.pdf").write_text("receipt", encoding="utf-8")
        (self.source / ".hidden.txt").write_text("hidden", encoding="utf-8")

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_dry_run_previews_without_moving(self) -> None:
        preview, result = organize_files(
            OrganizerConfig(self.source, self.destination, apply=False)
        )
        self.assertIn("DRY RUN", preview)
        self.assertEqual(2, result.planned)
        self.assertTrue((self.source / "budget.CSV").exists())
        self.assertFalse((self.destination / "data" / "budget.CSV").exists())

    def test_apply_moves_visible_files(self) -> None:
        preview, result = organize_files(
            OrganizerConfig(self.source, self.destination, apply=True)
        )
        self.assertIn("receipt.pdf", preview)
        self.assertEqual(2, result.moved)
        self.assertTrue((self.destination / "data" / "budget.CSV").exists())
        self.assertTrue((self.destination / "documents" / "receipt.pdf").exists())
        self.assertTrue((self.source / ".hidden.txt").exists())

    def test_existing_destination_gets_unique_name_in_plan(self) -> None:
        existing = self.destination / "documents" / "receipt.pdf"
        existing.parent.mkdir(parents=True)
        existing.write_text("existing", encoding="utf-8")
        plan = build_plan(OrganizerConfig(self.source, self.destination))
        receipt_move = next(move for move in plan if move.source.name == "receipt.pdf")
        self.assertEqual("receipt-1.pdf", receipt_move.destination.name)

    def test_rejects_destination_inside_source(self) -> None:
        nested_destination = self.source / "organized"
        with self.assertRaisesRegex(ValueError, "inside the source"):
            build_plan(OrganizerConfig(self.source, nested_destination))


if __name__ == "__main__":
    unittest.main()
```

This is a portfolio-ready beginner automation project because the safety rules are visible in the code and proven by tests.

## ⚠️ Common Mistakes

- Letting the destination folder live inside the source folder, then organizing the organizer's own output.
- Treating hidden files as normal files without asking whether they are config, secrets, or system files.
- Rebuilding the plan differently in preview mode and apply mode.
- Making apply mode the default.
- Forgetting tests for both dry-run and apply behavior.
- Adding deletion as a convenience feature before creating a recovery policy.

## 💡 Reminder

The capstone is complete when the learner can explain what the script refuses to do, not only what it does.

## 🧼 Clean-Code Lens

- Keep configuration, planning, preview, and applying separate.
- Use data classes for structured information.
- Keep the suffix mapping simple and visible.
- Validate dangerous layouts early.
- Test safety failures, not just successful moves.

## 🧪 Practice Tasks

1. Add a command-line wrapper with `argparse` and an explicit `--apply` flag.
2. Add a JSON run report with planned, moved, skipped, and dry-run fields.
3. Add a `--include-hidden` option and tests for both choices.
4. Add categories for archives and spreadsheets.
5. Write a project README that explains dry-run mode, sample usage, and safety limits.

## ✅ Knowledge Check

1. Why does the capstone reject a destination inside the source folder?
2. Why should apply mode not be the default?
3. Which tests prove that dry-run mode is safe?
4. Why are hidden files skipped in this beginner version?
5. Why is the project more employable when it includes tests?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: nested output loop, explicit approval, source still exists, hidden risk, evidence of reliability
END

PRACTICE
BEGIN
  EXTEND: argparse, JSON report, include-hidden option, category mapping, README
  VERIFY: dry run unchanged, apply moves expected files, unsafe layout rejected
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- A useful organizer is dry-run-first.
- Validation protects users from accidental broad changes.
- Planning and applying should share the same data.
- Tests turn safety promises into evidence.
- Beginner automation should refuse risky behavior clearly.

