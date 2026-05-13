# 06 - Safe Report Generator Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small report generator around Python 3.14 features.
- Validate input records before rendering.
- Render trusted t-string templates with escaped dynamic values.
- Stage, copy, move, and optionally compress report outputs safely.
- Design tests that prove behavior without depending on private data or fragile paths.

## 🧠 Layman Explanation

This capstone combines the month into one practical tool. Imagine a support team exports a small CSV or JSONL file every day. They want a readable HTML report and a compressed archive for storage. The tool should not trust every field blindly, overwrite old reports accidentally, or turn customer text into executable HTML.

The project is small enough for a learner to build, but serious enough to model real job expectations: validate input, separate responsibilities, document version requirements, test behavior, and keep safety decisions visible.

> Mental model: a report generator is a pipeline: read data, validate data, render output, stage files, publish files, archive files.

## 🌍 Why This Matters

Junior developers are often asked to automate reporting. The risky version is one giant script that reads a file, builds strings, writes output, and copies files with no clear boundaries. The professional version is a small system with testable parts.

This capstone demonstrates:

- Python 3.14 feature awareness.
- Safe rendering habits.
- File workflow discipline.
- Optional compression handling.
- Clear CLI behavior.
- Portfolio-ready documentation.

## 📚 Capstone Requirements

Build `safereport`, a local command-line report generator.

| Requirement | Detail |
|---|---|
| Input | Small CSV or JSONL file with customer, amount, status, and note fields |
| Validation | Required fields, non-empty customer, numeric amount, allowed status |
| Output | HTML report written to a staging folder first |
| Rendering | Trusted t-string templates, escaped dynamic values |
| Publishing | Move staged report into final `reports/` folder after validation |
| Archiving | Copy report into `archives/` and optionally write `.zst` archive |
| Metadata | Include a field documentation table from trusted annotations |
| Tests | Parser, validation, rendering, staging, archive decision, CLI exit behavior |
| Safety | No shell commands, no untrusted template evaluation, no silent overwrite |

## 🗂️ Suggested Project Layout

```text
safereport/
  README.md
  pyproject.toml
  src/
    safereport/
      __init__.py
      archive.py
      cli.py
      models.py
      paths.py
      render.py
      validation.py
  tests/
    test_archive.py
    test_paths.py
    test_render.py
    test_validation.py
```

Keep the tutorial files under `notes/`. Learners build their capstone in a separate project folder.

## 💻 Core Model and Validation Sketch

```python
from dataclasses import dataclass


ALLOWED_STATUSES = {"open", "review", "closed"}


@dataclass(frozen=True, slots=True)
class ReportRecord:
    customer: str
    amount: float
    status: str
    note: str


def validate_record(record: ReportRecord) -> None:
    if not record.customer.strip():
        raise ValueError("customer is required")
    if record.amount < 0:
        raise ValueError("amount must not be negative")
    if record.status not in ALLOWED_STATUSES:
        raise ValueError(f"unsupported status: {record.status}")
    if len(record.note) > 500:
        raise ValueError("note is too long")
```

The dataclass describes the shape. The validation function enforces business rules. Keep both.

## 💻 Rendering Sketch

Reuse the t-string renderer idea from Lesson 02:

```python
from html import escape
from string.templatelib import Interpolation, Template, convert


def render_html(template: Template) -> str:
    pieces: list[str] = []
    for part in template:
        if isinstance(part, str):
            pieces.append(part)
            continue
        if not isinstance(part, Interpolation):
            raise TypeError("Unsupported template part")

        value = convert(part.value, part.conversion)
        if part.format_spec:
            value = format(value, part.format_spec)
        pieces.append(escape(str(value), quote=True))
    return "".join(pieces)


def render_record_row(record: ReportRecord) -> str:
    return render_html(
        t"<tr><td>{record.customer}</td>"
        t"<td>{record.amount:.2f}</td>"
        t"<td>{record.status}</td>"
        t"<td>{record.note}</td></tr>"
    )
```

This is not a general web framework. It is a controlled renderer for trusted templates inside a local reporting tool.

## 💻 File Publishing Sketch

```python
from pathlib import Path


def write_staged_report(staging_dir: Path, file_name: str, html: str) -> Path:
    staging_dir.mkdir(parents=True, exist_ok=True)
    staged_path = staging_dir / file_name
    if staged_path.exists():
        raise FileExistsError(f"Staged file already exists: {staged_path.name}")
    staged_path.write_text(html, encoding="utf-8")
    return staged_path


def publish_report(staged_path: Path, reports_dir: Path) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    destination = reports_dir / staged_path.name
    if destination.exists():
        raise FileExistsError(f"Report already exists: {destination.name}")
    return staged_path.move(destination)
```

The report is not published until the HTML is fully written to staging. The final move refuses to overwrite an existing report.

## 💻 Optional Archive Sketch

```python
from importlib import import_module
from importlib.util import find_spec


def can_write_zstd_archive() -> bool:
    return find_spec("compression.zstd") is not None


def write_compressed_copy(source: Path, archive_path: Path) -> Path:
    if not can_write_zstd_archive():
        raise RuntimeError("compression.zstd is unavailable")
    if archive_path.exists():
        raise FileExistsError(f"Archive already exists: {archive_path.name}")

    zstd = import_module("compression.zstd")
    text = source.read_text(encoding="utf-8")
    with zstd.open(archive_path, "wt", encoding="utf-8", level=3) as archive:
        archive.write(text)
    return archive_path
```

Importing `compression.zstd` only after the support check gives users a clearer failure if their Python build lacks optional support.

## 🔐 Safety and Privacy Review

| Area | Required Decision |
|---|---|
| Input records | Validate fields before rendering |
| HTML output | Escape dynamic values |
| Templates | Keep templates in trusted source code |
| Files | Stage first, then publish |
| Overwrites | Refuse by default |
| Compression | Document that archives are not encrypted |
| Errors | Do not print full private records |
| Tests | Use temporary directories and sample fake data |

## 🧪 Testing Plan

| Test Area | Example |
|---|---|
| Validation | Reject empty customer, negative amount, unsupported status |
| Rendering | Escape `<script>` in customer or note fields |
| Paths | Refuse existing output file |
| Publishing | Staged file moves into final folder |
| Compression | Skip or report clearly when zstd is unavailable |
| CLI | Return nonzero exit codes for invalid input or output conflict |

## ⚠️ Common Mistakes

- Treating a dataclass as if it validates data automatically.
- Building HTML with plain f-strings and unescaped dynamic values.
- Loading template code from user-controlled files.
- Writing directly to the final report path before validation finishes.
- Compressing reports before reviewing sensitive fields.
- Letting an archive failure delete the plain HTML report.
- Testing with real customer data instead of safe fixtures.

## 💡 Reminder

The capstone is finished when each pipeline step can be tested alone and the full CLI can fail safely.

## 🧼 Clean-Code Lens

- Keep parsing, validation, rendering, paths, archiving, and CLI code in separate modules.
- Prefer clear exceptions at boundaries.
- Use `Path` consistently for filesystem paths.
- Keep compression optional unless the requirements say otherwise.
- Keep report templates trusted and reviewed.
- Keep test data fake, small, and representative.
- Document limitations honestly.

## 🧪 Practice Tasks

1. Create the project layout with `models.py`, `validation.py`, `render.py`, `paths.py`, `archive.py`, and `cli.py`.
2. Implement `ReportRecord` and validation tests.
3. Implement the t-string HTML renderer and test escaped dynamic values.
4. Implement staging and publishing with overwrite refusal.
5. Add optional `.zst` archive writing and a clear fallback message.
6. Write a README with Python 3.14 requirement, input format, output format, safety notes, and test commands.

## ✅ Knowledge Check

1. Why does the capstone validate records before rendering?
2. Why should templates come from trusted source code?
3. What problem does staging solve?
4. Why is compression optional in this project?
5. What evidence would show this capstone is ready for a portfolio?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: separate modules, src layout, tests folder, pyproject
END

TASK 2
BEGIN
  CONSIDER: record shape, explicit rules, allowed statuses, edge cases
END

TASK 3
BEGIN
  CONSIDER: Template iteration, html.escape, dynamic values, malicious-looking text
END

TASK 4
BEGIN
  CONSIDER: staging dir, final reports dir, FileExistsError, Path.move
END

TASK 5
BEGIN
  CONSIDER: compression.zstd, optional support, archive path, no data loss
END

TASK 6
BEGIN
  CONSIDER: requirements, examples, limitations, privacy, testing instructions
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: trust boundary, escaped HTML, no untrusted code evaluation, partial output, optional module, tests, README, clean CLI
END
```

## 🔗 Resources

- [Python 3.14 `string.templatelib` documentation](https://docs.python.org/3.14/library/string.templatelib.html)
- [Python 3.14 `annotationlib` documentation](https://docs.python.org/3.14/library/annotationlib.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `compression.zstd` documentation](https://docs.python.org/3.14/library/compression.zstd.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A useful report generator is a pipeline, not a pile of string operations.
- T-strings help separate trusted template text from dynamic values.
- Deferred annotations can support documentation, but validation must be explicit.
- `pathlib` copy and move helpers work best with clear staging and overwrite rules.
- Compression is useful, but privacy and compatibility still matter.
