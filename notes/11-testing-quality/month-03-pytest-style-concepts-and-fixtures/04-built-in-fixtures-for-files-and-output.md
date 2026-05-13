# Built-In Fixtures For Files And Output

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use pytest's `tmp_path` fixture for isolated temporary files.
- Use `capsys` to test printed output.
- Keep file tests away from real user folders.
- Explain why `pathlib.Path` is a good fit for modern tests.
- Review file and output tests for privacy and cleanup risks.

## 🧠 Layman Explanation

Some programs write files or print messages. You need to test that behavior without writing into your real Desktop, Documents, downloads, or project notes.

Pytest's built-in fixtures give you a safe sandbox for each test. `tmp_path` gives one test its own temporary folder. `capsys` lets a test read what the program printed.

> Key mental model: built-in fixtures give each test a clean workbench instead of using your real workspace.

## 🌍 Why This Matters

File tests are common in automation, reporting, data, desktop, finance, security, packaging, and CI workflows. Poor tests can overwrite files, leak private paths, or pass only on one machine. Good file tests use temporary paths and deterministic content.

| Built-In Fixture | What It Provides | Common Use |
|---|---|---|
| `tmp_path` | unique `pathlib.Path` folder | write and inspect test files |
| `capsys` | captured stdout/stderr | test printed summaries |
| `monkeypatch` | temporary environment changes | covered in the next lesson |

## 📚 Concept Walkthrough

`tmp_path` is a modern `pathlib.Path` object. It is unique for the test function, so tests do not fight over the same folder. `capsys.readouterr()` returns captured output after code prints.

| Test Concern | Safe Habit |
|---|---|
| Report file location | write under `tmp_path` |
| Output text | assert useful public text only |
| Private paths | do not print real home directories |
| Cleanup | let pytest manage temporary folders |

## 💻 Code Example: Temporary Report And Captured Output

Save this as `test_report_output.py`. Run it with `python test_report_output.py` or with `pytest test_report_output.py`.

```python
from __future__ import annotations

from pathlib import Path

import pytest


def build_report_lines(ticket_codes: list[str]) -> list[str]:
    if not ticket_codes:
        return ["No tickets need review."]
    return [f"- {code}" for code in sorted(ticket_codes)]


def write_review_report(folder: Path, ticket_codes: list[str]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    report_path = folder / "review-report.txt"
    lines = ["Support tickets needing review:", *build_report_lines(ticket_codes)]
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def print_report_summary(report_path: Path) -> None:
    line_count = len(report_path.read_text(encoding="utf-8").splitlines())
    print(f"Report ready: {report_path.name} ({line_count} lines)")


def test_writes_report_inside_tmp_path(tmp_path: Path) -> None:
    report_path = write_review_report(tmp_path / "reports", ["TICKET-2", "TICKET-1"])

    assert report_path.parent == tmp_path / "reports"
    assert report_path.name == "review-report.txt"
    assert report_path.read_text(encoding="utf-8").splitlines() == [
        "Support tickets needing review:",
        "- TICKET-1",
        "- TICKET-2",
    ]


def test_empty_report_uses_safe_message(tmp_path: Path) -> None:
    report_path = write_review_report(tmp_path, [])

    assert "No tickets need review." in report_path.read_text(encoding="utf-8")


def test_prints_summary_without_private_path(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    report_path = write_review_report(tmp_path, ["TICKET-9"])

    print_report_summary(report_path)
    captured = capsys.readouterr()

    assert "review-report.txt" in captured.out
    assert str(tmp_path) not in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The output test intentionally checks that the full temporary path is not printed. This teaches a privacy habit: logs and status messages should avoid exposing local machine details unless a user truly needs them.

## ⚠️ Common Mistakes

- Writing tests into the project root or a real user folder.
- Assuming a Windows path separator or a Unix path separator.
- Printing full local paths in messages that could become logs.
- Testing output by eyeballing the terminal instead of capturing it.
- Forgetting file encoding when reading and writing text.

## 💡 Reminder

File tests should prove behavior without depending on the developer's real folders.

## 🧼 Clean-Code Lens

- Accept `Path` objects as function arguments.
- Keep file writes inside caller-provided folders.
- Use explicit UTF-8 encoding.
- Assert public output, not private machine details.
- Keep reports deterministic by sorting data before writing.

## 🧪 Practice Tasks

1. Add a test that verifies the report ends with one newline.
2. Add a test for three unsorted ticket codes.
3. Change the summary format in a note, then list which test would need updating.
4. Add one assertion that no full temporary path appears in output.
5. Explain why `tmp_path` is safer than writing to `Path.home()`.

## ✅ Knowledge Check

1. What type of object does `tmp_path` provide?
2. Why should file tests avoid real user folders?
3. What does `capsys.readouterr()` help verify?
4. Why does the example hide the full temporary path from printed output?
5. What makes the report deterministic?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: newline check, sorting case, path privacy assertion
  REVIEW: output contract, safe temporary folder
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pathlib.Path, isolation, captured stdout, privacy, sorted lines
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: tempfile](https://docs.python.org/3.14/library/tempfile.html)
- [Official pytest documentation: temporary directories and files](https://docs.pytest.org/en/stable/how-to/tmp_path.html)
- [Official pytest documentation: capture stdout and stderr](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html)

## 🧭 Takeaways

- `tmp_path` gives each file test an isolated `Path` workspace.
- `capsys` lets tests verify printed output.
- Good output tests avoid leaking private local paths.
- Deterministic file content makes failures easier to understand.
