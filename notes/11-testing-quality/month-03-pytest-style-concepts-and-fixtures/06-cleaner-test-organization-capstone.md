# Cleaner Test Organization Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Organize a small pytest-style suite around behavior.
- Combine parametrization, fixtures, `tmp_path`, `capsys`, and `monkeypatch`.
- Test validation, report writing, printed output, and environment-controlled behavior.
- Keep the capstone local-only and privacy-safe.
- Review a pytest suite for clarity and maintainability.

## 🧠 Layman Explanation

This capstone is about turning scattered checks into a small, readable test suite. Each test should answer one useful question. Each fixture should make setup clearer. Each boundary should be fake or temporary.

The project is a fictional support checklist reporter. It validates checklist items, decides what needs review, writes a local report, and prints a short summary.

> Key mental model: a clean test suite is a map of the promises your code makes.

## 🌍 Why This Matters

Teams use tests as shared evidence. A clean suite helps reviewers understand what behavior is protected, helps new developers change code safely, and helps CI report failures in a useful way.

| Capstone Part | Testing Habit |
|---|---|
| Checklist validation | invalid cases and exact messages |
| Review decision | parametrized business rules |
| Report writing | `tmp_path` isolation |
| Printed summary | `capsys` capture |
| Feature flag | `monkeypatch` environment control |

## 📚 Concept Walkthrough

The capstone keeps production behavior and tests in one file so you can run it easily, but the organization mirrors a real project:

| Section | Responsibility |
|---|---|
| Data model | represent one checklist item |
| Business rules | validate, classify, and format |
| Boundary functions | write reports and print summaries |
| Fixtures | provide fresh sample data |
| Tests | protect one behavior at a time |

In a real repository, production code would usually live under `src/` and tests under `tests/`.

## 💻 Code Example: Pytest-Style Checklist Suite

Save this as `test_checklist_suite.py`. Run it with `python test_checklist_suite.py` or with `pytest test_checklist_suite.py`.

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pytest


@dataclass(frozen=True)
class ChecklistItem:
    code: str
    title: str
    severity: str
    owner: str
    done: bool


def normalize_severity(raw_severity: str) -> str:
    cleaned = raw_severity.strip().title()
    if cleaned not in {"Low", "Normal", "High"}:
        raise ValueError("severity must be Low, Normal, or High")
    return cleaned


def build_item(code: str, title: str, severity: str, owner: str, done: bool) -> ChecklistItem:
    clean_code = code.strip().upper()
    clean_title = title.strip()
    clean_owner = owner.strip()
    if not clean_code:
        raise ValueError("code is required")
    if not clean_title:
        raise ValueError("title is required")
    if not clean_owner:
        raise ValueError("owner is required")
    return ChecklistItem(
        code=clean_code,
        title=clean_title,
        severity=normalize_severity(severity),
        owner=clean_owner,
        done=done,
    )


def needs_review(item: ChecklistItem) -> bool:
    strict_mode = os.environ.get("CHECKLIST_STRICT_MODE", "off").strip().lower() == "on"
    if item.severity == "High" and not item.done:
        return True
    if strict_mode and item.severity == "Normal" and not item.done:
        return True
    return False


def format_item(item: ChecklistItem) -> str:
    marker = "done" if item.done else "open"
    return f"{item.code} | {item.severity} | {marker} | {item.title} | owner: {item.owner}"


def write_review_report(folder: Path, items: list[ChecklistItem]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    report_path = folder / "checklist-review.txt"
    review_lines = [format_item(item) for item in items if needs_review(item)]
    if not review_lines:
        review_lines = ["No checklist items need review."]
    report_path.write_text("\n".join(review_lines) + "\n", encoding="utf-8")
    return report_path


def print_review_summary(report_path: Path) -> None:
    line_count = len(report_path.read_text(encoding="utf-8").splitlines())
    print(f"Checklist review written to {report_path.name}: {line_count} line(s)")


@pytest.fixture
def make_item() -> Callable[..., ChecklistItem]:
    def factory(
        code: str = "CHK-1",
        title: str = "Confirm backup settings",
        severity: str = "High",
        owner: str = "Training Team",
        done: bool = False,
    ) -> ChecklistItem:
        return build_item(code, title, severity, owner, done)

    return factory


@pytest.mark.parametrize(
    "raw_severity, expected",
    [("low", "Low"), (" NORMAL ", "Normal"), ("High", "High")],
    ids=["low", "normal with spaces", "high"],
)
def test_normalizes_supported_severities(raw_severity: str, expected: str) -> None:
    assert normalize_severity(raw_severity) == expected


@pytest.mark.parametrize(
    "code, title, owner, message",
    [
        (" ", "Title", "Owner", "code is required"),
        ("CHK-2", " ", "Owner", "title is required"),
        ("CHK-3", "Title", " ", "owner is required"),
    ],
    ids=["blank code", "blank title", "blank owner"],
)
def test_rejects_missing_required_fields(
    code: str,
    title: str,
    owner: str,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        build_item(code, title, "Normal", owner, False)


def test_high_open_item_needs_review(make_item: Callable[..., ChecklistItem]) -> None:
    item = make_item(severity="High", done=False)

    assert needs_review(item) is True


def test_normal_open_item_uses_strict_mode(
    make_item: Callable[..., ChecklistItem],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = make_item(severity="Normal", done=False)
    monkeypatch.setenv("CHECKLIST_STRICT_MODE", "on")

    assert needs_review(item) is True


def test_done_item_does_not_need_review_even_in_strict_mode(
    make_item: Callable[..., ChecklistItem],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item = make_item(severity="High", done=True)
    monkeypatch.setenv("CHECKLIST_STRICT_MODE", "on")

    assert needs_review(item) is False


def test_writes_review_report_under_tmp_path(
    tmp_path: Path,
    make_item: Callable[..., ChecklistItem],
) -> None:
    report_path = write_review_report(
        tmp_path / "reports",
        [make_item(code="chk-2"), make_item(code="chk-1", done=True)],
    )

    assert report_path.parent == tmp_path / "reports"
    assert report_path.read_text(encoding="utf-8").splitlines() == [
        "CHK-2 | High | open | Confirm backup settings | owner: Training Team"
    ]


def test_prints_summary_without_full_temporary_path(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    make_item: Callable[..., ChecklistItem],
) -> None:
    report_path = write_review_report(tmp_path, [make_item()])

    print_review_summary(report_path)
    captured = capsys.readouterr()

    assert "checklist-review.txt" in captured.out
    assert str(tmp_path) not in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This capstone uses several pytest features together, but each test remains small. The suite avoids real user files, real accounts, live services, shell execution, and secrets.

## ⚠️ Common Mistakes

- Mixing every feature into every test.
- Letting a fixture hide the exact business scenario.
- Testing `tmp_path` itself instead of the program's file behavior.
- Printing full local paths in status output.
- Treating a tidy pytest suite as a replacement for code review.

## 💡 Reminder

A clean suite is not the suite with the fewest lines. It is the suite where failures point to the broken promise quickly.

## 🧼 Clean-Code Lens

- Keep validation rules close to the production function they protect.
- Use fixtures for repeated safe setup.
- Use parametrization for repeated rule examples.
- Use built-in fixtures for boundaries.
- Keep report output deterministic and privacy-aware.

## 🧪 Practice Tasks

1. Add a test for unsupported severity.
2. Add a parametrized test for strict mode values `"on"` and `"off"`.
3. Add a report test for an empty review list.
4. Split the capstone into imagined `checklist.py` and `test_checklist.py` sections in notes.
5. Write a code-review note identifying two protected behaviors and two untested behaviors.

## ✅ Knowledge Check

1. Which tests use parametrization?
2. Which tests use fixtures supplied by pytest itself?
3. Why does the capstone avoid printing the full temporary path?
4. What behavior does `monkeypatch` isolate?
5. Why might production code and tests be split into separate files in a real project?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: unsupported severity, strict mode cases, empty report case
  DESIGN: production file versus test file
  REVIEW: protected behavior, untested behavior
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: severity and required fields, tmp_path/capsys/monkeypatch, path privacy, env flag, project organization
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official pytest documentation: fixtures](https://docs.pytest.org/en/latest/explanation/fixtures.html)
- [Official pytest documentation: parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [Official pytest documentation: built-in fixtures reference](https://docs.pytest.org/en/stable/reference/fixtures.html)

## 🧭 Takeaways

- Cleaner pytest organization combines small tests, clear names, fixtures, and focused scenario tables.
- Built-in fixtures keep file, output, and environment boundaries safe.
- A good capstone suite protects real behavior without touching real private data.
- Test organization is a professional communication tool, not just a runner requirement.
