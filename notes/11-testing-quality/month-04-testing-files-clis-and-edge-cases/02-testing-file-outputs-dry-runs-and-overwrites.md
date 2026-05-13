# Testing File Outputs, Dry-Runs, And Overwrites

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test file-writing code without touching real folders.
- Explain why dry-run behavior is a safety feature.
- Verify overwrite protection.
- Assert file contents and returned paths.
- Keep output functions predictable and reviewable.

## 🧠 Layman Explanation

Writing files is like putting labels on boxes in a storage room. A mistake can cover an old label, put a box in the wrong place, or leave someone unsure what changed.

Tests give you a practice storage room. You can create a temporary folder, write files there, check the result, and throw the folder away after the test run.

> Key mental model: a safe file-writing program can explain what it would do before it changes anything.

## 🌍 Why This Matters

Programs that generate reports, organize folders, export backups, or update configuration can cause real damage if they overwrite files silently. A professional script should make writes explicit, predictable, and testable.

| Behavior | Test Question |
|---|---|
| Dry-run preview | Does the program report the intended output without writing it? |
| Normal write | Does the file contain exactly the expected text? |
| Existing file | Does the program refuse to overwrite by default? |
| Explicit overwrite | Does overwrite happen only when requested? |

## 📚 Concept Walkthrough

A clean output function should usually separate planning from applying:

| Step | Meaning | Why It Helps Testing |
|---|---|---|
| Build content | Create the report text in memory | Easy to assert as a string. |
| Choose path | Decide where the file belongs | Easy to inspect before writing. |
| Dry-run | Return a preview instead of writing | Prevents accidental mutation. |
| Apply | Write only when requested | Clear behavior under test. |

## 💻 Code Example: Test A Safe Report Writer

Save this as `test_report_writer.py`. Run it with `python test_report_writer.py` or `pytest test_report_writer.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass(frozen=True)
class WriteResult:
    path: Path
    content: str
    written: bool


def build_summary_report(rows: list[tuple[str, int]]) -> str:
    if not rows:
        return "No records were selected.\n"
    lines = ["Category Summary", "================"]
    for category, count in rows:
        if count < 0:
            raise ValueError("count cannot be negative")
        lines.append(f"{category}: {count}")
    return "\n".join(lines) + "\n"


def write_summary_report(
    folder: Path,
    filename: str,
    rows: list[tuple[str, int]],
    *,
    dry_run: bool = True,
    overwrite: bool = False,
) -> WriteResult:
    if not filename.endswith(".txt"):
        raise ValueError("filename must end with .txt")

    content = build_summary_report(rows)
    output_path = folder / filename

    if dry_run:
        return WriteResult(output_path, content, False)

    folder.mkdir(parents=True, exist_ok=True)
    if output_path.exists() and not overwrite:
        raise FileExistsError(f"{filename} already exists")
    output_path.write_text(content, encoding="utf-8")
    return WriteResult(output_path, content, True)


def test_dry_run_returns_preview_without_writing(tmp_path: Path) -> None:
    result = write_summary_report(
        tmp_path,
        "summary.txt",
        [("Billing", 3), ("Access", 2)],
        dry_run=True,
    )

    assert result.written is False
    assert result.path == tmp_path / "summary.txt"
    assert "Billing: 3" in result.content
    assert not result.path.exists()


def test_write_creates_report_file(tmp_path: Path) -> None:
    result = write_summary_report(
        tmp_path,
        "summary.txt",
        [("Hardware", 1)],
        dry_run=False,
    )

    assert result.written is True
    assert result.path.read_text(encoding="utf-8") == result.content


def test_refuses_to_overwrite_by_default(tmp_path: Path) -> None:
    existing = tmp_path / "summary.txt"
    existing.write_text("original\n", encoding="utf-8")

    with pytest.raises(FileExistsError, match="summary.txt already exists"):
        write_summary_report(tmp_path, "summary.txt", [("Billing", 1)], dry_run=False)

    assert existing.read_text(encoding="utf-8") == "original\n"


def test_overwrite_requires_explicit_permission(tmp_path: Path) -> None:
    existing = tmp_path / "summary.txt"
    existing.write_text("original\n", encoding="utf-8")

    write_summary_report(
        tmp_path,
        "summary.txt",
        [("Billing", 4)],
        dry_run=False,
        overwrite=True,
    )

    assert existing.read_text(encoding="utf-8").endswith("Billing: 4\n")


def test_rejects_negative_counts_before_writing(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="count cannot be negative"):
        write_summary_report(tmp_path, "summary.txt", [("Billing", -1)], dry_run=False)

    assert not (tmp_path / "summary.txt").exists()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The tests verify both the return value and the real file content under a temporary folder. The overwrite test proves the original content survives when overwrite permission is missing.

## ⚠️ Common Mistakes

- Making write functions mutate files by default when a preview mode would be safer.
- Testing that a file exists without checking its contents.
- Allowing overwrite flags but never testing the refusal path.
- Creating output in the project root during tests.
- Generating reports with nondeterministic order, timestamps, or machine-specific paths unless those values are intentionally controlled.

## 💡 Reminder

For file tools, "nothing was written" is a behavior worth testing.

## 🧼 Clean-Code Lens

- Return a small result object so callers can inspect what happened.
- Build report text separately from writing it.
- Make dry-run the default for risky tools.
- Require explicit overwrite permission.
- Keep generated output deterministic for easy review.

## 🧪 Practice Tasks

1. Add a test for a filename that does not end in `.txt`.
2. Add a test for an empty row list.
3. Add a test that verifies the output folder is created during a real write.
4. Change the report title and update the tests intentionally.
5. Write a code-review note explaining why `dry_run=True` is the default.

## ✅ Knowledge Check

1. Why does the dry-run test assert that the file does not exist?
2. What does the overwrite refusal test protect?
3. Why is `build_summary_report()` separate from `write_summary_report()`?
4. What makes generated output easier to test?
5. Why should tests avoid writing to the project root?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: extension validation, empty report, folder creation
  UPDATE: expected title
  REVIEW: preview-first safety
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: no side effect, existing data, separation, deterministic output, isolated temp folder
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official pytest documentation: tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html)

## 🧭 Takeaways

- File output tests should verify both side effects and no-side-effect paths.
- Dry-run behavior is a professional safety feature.
- Overwrite rules should be explicit and tested.
- Small result objects make file tools easier to inspect and automate.
