# Integration-Style Tests For File Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what an integration-style file test checks.
- Build a temporary mini-workspace for a workflow.
- Test planning and applying as separate behaviors.
- Assert final files, skipped files, and summaries.
- Keep integration tests useful without making them huge.

## 🧠 Layman Explanation

A unit test checks one part. An integration-style test checks whether a few parts work together. For a file workflow, that means creating a tiny fake folder, running the workflow, and checking the final folder state.

It is like rehearsing a moving day with three labeled boxes before trusting the full warehouse process.

> Key mental model: an integration-style test should be small enough to understand and complete enough to prove the workflow promise.

## 🌍 Why This Matters

File tools often pass unit tests but fail when the pieces meet: the scanner finds the wrong files, the planner makes a bad destination, or the apply step writes somewhere unexpected.

| Unit Test Focus | Integration-Style Focus |
|---|---|
| `extension_bucket(Path("a.csv"))` | A folder with CSV, TXT, and hidden files produces the expected plan. |
| `safe_child_path(root, name)` | The workflow skips unsafe or unsupported entries. |
| `write_report()` | The workflow creates the report and expected output folders. |
| `main(arguments)` | The command returns the correct exit code and summary. |

## 📚 Concept Walkthrough

A useful file-workflow integration test usually follows this shape:

| Step | Test Action |
|---|---|
| Arrange | Create a temporary folder and sample files. |
| Act | Run the workflow function. |
| Assert files | Check files moved, copied, or preserved. |
| Assert summary | Check counts and messages. |
| Assert safety | Check skipped or protected files stayed put. |

Do not make one test cover every possible edge case. Use one integration test for the main workflow, then focused tests for specific risks.

## 💻 Code Example: Test A Mini File Workflow

Save this as `test_file_workflow.py`. Run it with `python test_file_workflow.py` or `pytest test_file_workflow.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from shutil import move

import pytest


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path


@dataclass(frozen=True)
class WorkflowResult:
    moves: list[PlannedMove]
    skipped: list[str]
    applied: bool


def category_for(path: Path) -> str:
    if path.is_dir():
        return "skip-folder"
    if path.name.startswith("."):
        return "skip-hidden"
    suffix = path.suffix.lower().lstrip(".")
    return suffix if suffix else "no-extension"


def plan_organization(folder: Path) -> WorkflowResult:
    moves: list[PlannedMove] = []
    skipped: list[str] = []
    for item in sorted(folder.iterdir(), key=lambda path: path.name.lower()):
        category = category_for(item)
        if category.startswith("skip-"):
            skipped.append(f"{item.name}: {category}")
            continue
        destination = folder / "organized" / category / item.name
        if destination.exists():
            skipped.append(f"{item.name}: destination exists")
            continue
        moves.append(PlannedMove(item, destination))
    return WorkflowResult(moves, skipped, False)


def apply_plan(result: WorkflowResult) -> WorkflowResult:
    for planned in result.moves:
        planned.destination.parent.mkdir(parents=True, exist_ok=True)
        move(str(planned.source), str(planned.destination))
    return WorkflowResult(result.moves, result.skipped, True)


def summarize(result: WorkflowResult) -> str:
    mode = "applied" if result.applied else "planned"
    return f"{len(result.moves)} move(s) {mode}; {len(result.skipped)} skipped"


def test_plan_organization_keeps_workflow_dry_run(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / "readme").write_text("notes\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")
    (tmp_path / "nested").mkdir()

    result = plan_organization(tmp_path)

    assert summarize(result) == "2 move(s) planned; 2 skipped"
    assert [move.destination.relative_to(tmp_path).as_posix() for move in result.moves] == [
        "organized/csv/invoice.csv",
        "organized/no-extension/readme",
    ]
    assert (tmp_path / "invoice.csv").exists()
    assert (tmp_path / "readme").exists()


def test_apply_plan_moves_files_and_preserves_skipped_entries(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")

    planned = plan_organization(tmp_path)
    applied = apply_plan(planned)

    assert summarize(applied) == "1 move(s) applied; 1 skipped"
    assert not (tmp_path / "invoice.csv").exists()
    assert (tmp_path / "organized" / "csv" / "invoice.csv").read_text(encoding="utf-8").startswith("id,total")
    assert (tmp_path / ".env").exists()


def test_plan_skips_existing_destination(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("new\n", encoding="utf-8")
    destination = tmp_path / "organized" / "csv" / "invoice.csv"
    destination.parent.mkdir(parents=True)
    destination.write_text("old\n", encoding="utf-8")

    result = plan_organization(tmp_path)

    assert result.moves == []
    assert result.skipped == ["invoice.csv: destination exists", "organized: skip-folder"]
    assert destination.read_text(encoding="utf-8") == "old\n"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The first test proves planning does not move files. The second test proves applying the plan moves only the intended file. The third test protects existing output from accidental overwrite.

## ⚠️ Common Mistakes

- Calling a test "integration" and then making it too large to diagnose.
- Testing a workflow only after it mutates files, with no dry-run coverage.
- Forgetting to assert skipped files remain in place.
- Depending on the order returned by the filesystem instead of sorting deliberately.
- Treating an output folder as an input file in later scans without testing that behavior.

## 💡 Reminder

Integration-style tests should prove the pieces work together, but they still need a clear story.

## 🧼 Clean-Code Lens

- Plan before apply.
- Sort discovered files for deterministic tests.
- Return a result object with moves, skips, and mode.
- Keep skipped reasons specific enough for review.
- Use focused edge-case tests beside one main workflow test.

## 🧪 Practice Tasks

1. Add a test for a `.txt` file.
2. Add a rule that skips the `organized` folder before destination checks.
3. Add a test that applies two planned moves.
4. Add a report-writing function and test it under `tmp_path`.
5. Write a review note identifying which tests are integration-style and which are focused edge tests.

## ✅ Knowledge Check

1. What makes a file workflow test integration-style?
2. Why does the planner sort files?
3. Why does the first test check that source files still exist?
4. What does the existing-destination test protect?
5. Why should a workflow return a structured result?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: txt file, organized skip rule, multiple moves, report writer
  REVIEW: workflow tests versus edge tests
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pieces together, deterministic order, dry-run proof, overwrite prevention, inspectable result
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: shutil](https://docs.python.org/3.14/library/shutil.html)
- [Official pytest documentation: tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html)

## 🧭 Takeaways

- Integration-style file tests create a tiny real workflow inside a temporary folder.
- Dry-run and apply modes deserve separate tests.
- Skipped files and overwrite rules are part of the workflow contract.
- Deterministic ordering makes file tests easier to trust.
