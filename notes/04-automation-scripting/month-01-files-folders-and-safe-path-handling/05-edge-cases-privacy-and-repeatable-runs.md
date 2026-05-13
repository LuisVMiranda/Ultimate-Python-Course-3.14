# 05 - Edge Cases, Privacy, and Repeatable Runs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize common filesystem edge cases before apply mode.
- Produce a local run report without leaking unnecessary private paths.
- Explain why repeatable automation should be safe to rerun.
- Handle hidden files and folders intentionally.
- Review automation output through a security and reliability lens.

## 🧠 Layman Explanation

The happy path is the easy case: a folder contains a few normal files, every destination is empty, and nothing changes while the script runs.

Real folders are messier. They may contain hidden files, subfolders, duplicate names, private filenames, very large files, or files that another program is using. Safe automation has a policy for the messy cases.

> Key mental model: repeatable scripts need rules for what they will do and what they will refuse to do.

## 🌍 Why This Matters

Automation becomes professional when it can be rerun without creating confusion. A script that fails halfway should leave enough evidence for the user to understand what happened. A script that succeeds should produce a small report that can be reviewed without exposing private data unnecessarily.

| Concern | Bad Habit | Safer Habit |
|---|---|---|
| Hidden files | Move them accidentally | Skip or require an explicit option |
| Subfolders | Recurse without warning | Start with direct files only |
| Private names | Publish full absolute paths | Report short names or local relative paths |
| Repeated run | Duplicate every output | Skip existing destinations or choose unique names |
| Partial failure | Print "done" anyway | Count moved, skipped, and failed items |

## 📚 Concept Walkthrough

A run report is not a full audit log. It is a concise record of what the script decided.

| Report Field | Purpose |
|---|---|
| `planned` | Number of files considered for movement |
| `moved` | Number actually moved in apply mode |
| `skipped` | Number intentionally not moved |
| `dry_run` | Whether the filesystem was changed |
| `categories` | Summary by category |
| `notes` | Warnings a user should read |

The report should avoid sensitive details unless they are needed for local troubleshooting.

## 💻 Code Example

This example builds a privacy-aware summary from a move plan.

```python
from __future__ import annotations

import json
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


def is_hidden(path: Path) -> bool:
    return path.name.startswith(".")


def safe_display_name(path: Path) -> str:
    return path.name


def summarize_plan(plan: list[PlannedMove], *, dry_run: bool) -> dict[str, object]:
    categories: dict[str, int] = {}
    skipped_names: list[str] = []

    for move in plan:
        categories[move.category] = categories.get(move.category, 0) + 1
        if is_hidden(move.source):
            skipped_names.append(safe_display_name(move.source))

    notes = []
    if skipped_names:
        notes.append("Hidden files require an explicit policy before movement.")
    if len(plan) > 50:
        notes.append("Large plans should be reviewed carefully before apply mode.")

    return {
        "dry_run": dry_run,
        "planned": len(plan),
        "categories": categories,
        "hidden_files_seen": len(skipped_names),
        "example_skipped_names": skipped_names[:3],
        "notes": notes,
    }


def write_report(report: dict[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class ReportingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l05"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_summary_counts_categories_and_hidden_files(self) -> None:
        plan = [
            PlannedMove(Path("incoming/report.pdf"), Path("organized/documents/report.pdf"), "documents"),
            PlannedMove(Path("incoming/.secret.txt"), Path("organized/documents/.secret.txt"), "documents"),
            PlannedMove(Path("incoming/photo.png"), Path("organized/images/photo.png"), "images"),
        ]
        report = summarize_plan(plan, dry_run=True)
        self.assertEqual(3, report["planned"])
        self.assertEqual({"documents": 2, "images": 1}, report["categories"])
        self.assertEqual(1, report["hidden_files_seen"])
        self.assertIn("Hidden files", report["notes"][0])

    def test_report_writes_json(self) -> None:
        report_path = self.workspace / "reports" / "run-report.json"
        write_report({"dry_run": True, "planned": 0}, report_path)
        loaded = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertTrue(loaded["dry_run"])


if __name__ == "__main__":
    unittest.main()
```

Notice that the report stores short names for skipped hidden files, not full absolute paths. In a local troubleshooting tool, full paths may be acceptable. In a shared report, they can reveal usernames, client names, project names, or sensitive document titles.

## ⚠️ Common Mistakes

- Treating hidden files as ordinary files without asking why they are hidden.
- Writing full absolute paths into reports that may be emailed or committed.
- Making reruns create duplicate nested folders such as `organized/organized/organized`.
- Reporting only successes and hiding skipped files.
- Assuming a script is safe because it worked once on a tiny sample.
- Forgetting that filenames themselves may contain private information.

## 💡 Reminder

Repeatable automation is conservative: it should be safe to preview again, safe to rerun, and clear when it refuses to act.

## 🧼 Clean-Code Lens

- Keep report generation separate from file movement.
- Prefer aggregate counts over unnecessary private details.
- Store reports in a predictable local output folder.
- Add notes when the script sees edge cases.
- Design reruns so existing output is handled intentionally.

## 🧪 Practice Tasks

1. Add a `failed` count to the report shape.
2. Add a report field for the script version.
3. Add an option that includes relative source paths only when `include_details=True`.
4. Add a warning when the destination folder is inside the source folder.
5. Write a short privacy checklist for deciding whether a run report can be shared.

## ✅ Knowledge Check

1. Why can filenames be private information?
2. Why should hidden files have an explicit policy?
3. What makes an automation script safe to rerun?
4. Why are aggregate counts often safer than full path lists?
5. What should a report say when files were skipped?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: client names, hidden intent, idempotent behavior, privacy by minimization, visible skips
END

PRACTICE
BEGIN
  EXTEND: failed count, version field, detail option, nested destination warning, privacy checklist
  WATCH: avoid leaking absolute paths by default
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)

## 🧭 Takeaways

- Edge cases need policies before apply mode.
- Reports should explain decisions without oversharing.
- Hidden files and private names deserve caution.
- Rerunnable scripts avoid duplicate chaos.
- Security review belongs in everyday automation.

