# 06 - File Organizer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small multi-file Python project before writing the full program.
- Build a dry-run-first file organizer CLI.
- Separate command-line parsing, planning logic, reporting, and file-changing behavior.
- Apply safe filesystem habits when moving files.
- Write focused tests for the risky parts of the project.
- Review the finished project against professional quality gates.

## 🧠 Layman Explanation

The capstone is a careful assistant for a messy folder. It looks at each file, decides which labeled folder it belongs in, shows you the plan, and only moves files when you clearly ask it to.

It should behave like a responsible helper, not like a rushed cleaner throwing things into boxes.

> Mental model: useful automation earns trust by showing its plan before it acts.

A beginner version of this project might move files directly from one folder to another. A professional version pauses first. It asks: "What will I move? Where will it go? What could go wrong? Can I test the decision without touching real files?"

That pause is the difference between a script that merely works once and a tool another person can trust.

## 🌍 Why This Matters

Small file tools are realistic job-market projects. They show that you can:

- Organize code across modules.
- Use the standard library.
- Build a CLI.
- Handle user-controlled paths safely.
- Test logic before touching files.
- Write a practical `README.md`.

Those are early professional signals. The project is simple, but the habits scale into backend tools, data pipelines, security utilities, operations scripts, desktop utilities, and internal automation.

In real work, file automation often touches exports, reports, invoices, logs, customer attachments, backups, or generated build artifacts. A weak tool can overwrite data, leak private folder names into shared logs, or silently move the wrong files. A strong tool makes its behavior visible, testable, and reversible enough for the risk level.

## 📚 Project Requirements

| Area | Requirement | Professional Reason |
|---|---|---|
| Input | Accept one source folder from the command line | The user controls the workspace. |
| Output | Accept an output folder, defaulting to `organized` | The destination is explicit and repeatable. |
| Safety | Preview by default; move only with `--apply` | Accidental file moves are expensive. |
| Planning | Categorize files by extension | Rules are visible and easy to test. |
| Conflicts | Avoid overwriting existing files | User data must be protected. |
| Scope | Skip folders and focus on regular files | The first version should avoid recursion surprises. |
| Reporting | Print a summary without exposing unnecessary full paths | Logs may be copied into tickets or chats. |
| Tests | Cover category, conflict naming, plan generation, and apply behavior | Risky decisions need executable proof. |
| Documentation | Explain setup, preview, apply, and tests | Another learner should be able to run it. |

### Minimum Viable Version

The minimum version is not "every feature you can imagine." It is the smallest version that teaches the core professional habits:

1. It accepts a source folder.
2. It builds a move plan.
3. It prints the plan.
4. It does not move anything unless `--apply` is present.
5. It avoids overwriting an existing destination.
6. It has tests for the planner.

Delay recursion, configuration files, file watching, duplicate detection, and graphical interfaces. Those are useful later, but they distract from the Month 02 goal: modules, imports, files, CLIs, and tests.

## 🧱 Suggested Project Layout

```text
file_organizer/
  README.md
  organizer/
    __init__.py
    planner.py
    reporter.py
    cli.py
  tests/
    test_planner.py
    test_cli.py
  sample_files/
    invoice.pdf
    photo.jpg
    notes.txt
```

Do not store real private files in `sample_files/`. Use harmless practice files such as empty text files, fictional invoices, and sample names that do not reveal real people or companies.

| File | Job |
|---|---|
| `planner.py` | Decide categories, validate folders, build plans, and move files when asked. |
| `reporter.py` | Turn a plan into readable preview text. |
| `cli.py` | Parse arguments, call the planner, print output, and return an exit code. |
| `test_planner.py` | Test category mapping, destination naming, and plan generation. |
| `test_cli.py` | Test that command-line flows return the expected status without touching real files. |
| `README.md` | Explain setup, dry-run behavior, apply behavior, and test commands. |

This layout keeps the terminal-specific code away from the decision-making code. That makes the project easier to test and easier to extend later.

## 📚 Architecture Contract

Before coding, write the contract of each layer in plain English.

| Layer | It May Do | It Must Not Do |
|---|---|---|
| Parser | Convert command-line text into options | Move files, scan folders, or decide categories |
| Planner | Inspect source entries and build `PlannedMove` objects | Print terminal output or call `sys.exit()` |
| Reporter | Format the plan for humans | Change files or hide warnings |
| Applier | Create destination folders and move files | Recalculate unrelated decisions silently |
| Tests | Create temporary fixtures and verify behavior | Depend on a real Downloads folder |

> Professional boundary: when a function both decides what should happen and performs the side effect, it becomes harder to test, harder to debug, and easier to misuse.

The most important design choice is to make the plan a real data structure. Do not let the plan exist only as printed text. Printed text is for humans. A structured plan is for tests, review, and safe execution.

## 💻 Planner Responsibilities

`organizer/planner.py` should contain logic that can be tested without the terminal:

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str
```

The planner should eventually include:

- `category_for(path: Path) -> str`
- `validate_source_folder(source: Path) -> None`
- `validate_output_folder(source: Path, output: Path) -> None`
- `unique_destination(destination: Path) -> Path`
- `build_plan(source: Path, output: Path) -> list[PlannedMove]`
- `apply_plan(plan: list[PlannedMove]) -> int`

Keep `apply_plan()` small. It is the function that changes files, so it deserves the most caution.

### Category Rules

Start with a small, explicit mapping:

```python
from pathlib import Path


CATEGORY_BY_SUFFIX = {
    ".pdf": "documents",
    ".docx": "documents",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".csv": "data",
    ".txt": "text",
}


def category_for(path: Path) -> str:
    return CATEGORY_BY_SUFFIX.get(path.suffix.lower(), "other")
```

This is intentionally simple. The value is not the mapping itself; the value is that the mapping is obvious, testable, and easy to discuss during review.

### Source Validation

A good CLI fails early with a useful message. It should not wait until a lower-level file operation crashes with a confusing traceback.

```python
from pathlib import Path


def validate_source_folder(source: Path) -> None:
    if not source.exists():
        raise ValueError("Source folder does not exist.")
    if not source.is_dir():
        raise ValueError("Source path must be a folder.")
```

Notice that this function raises a normal exception instead of printing and exiting. That keeps it usable from tests, scripts, and future interfaces.

### Output Validation

The output folder should not accidentally be the same as the source folder. A beginner may pass `.` as both source and output without understanding the consequences.

```python
from pathlib import Path


def validate_output_folder(source: Path, output: Path) -> None:
    source_resolved = source.resolve()
    output_resolved = output.resolve()

    if output_resolved == source_resolved:
        raise ValueError("Output folder must be different from the source folder.")
```

For Month 02, keep this rule conservative. Later versions could allow an output folder inside the source, but that adds recursion and self-processing concerns. The first version should be easy to reason about.

## 🧭 Planning Without Side Effects

Plan generation should inspect files and return data. It should not move anything.

```python
from pathlib import Path


def build_destination(file_path: Path, output: Path) -> Path:
    category = category_for(file_path)
    return output / category / file_path.name
```

The full `build_plan()` function should follow this behavior:

| Step | Behavior |
|---|---|
| Validate | Confirm source is an existing folder. |
| Inspect | Iterate over entries in sorted order for predictable output. |
| Filter | Skip folders and non-regular entries. |
| Categorize | Use `category_for()` with lowercase suffix handling. |
| Resolve conflicts | Use `unique_destination()` before recording the destination. |
| Return | Return a list of `PlannedMove` objects. |

Predictable ordering matters. If your tests and previews show files in a different order every run, the tool feels unstable even when the logic is correct.

## 🛡️ Conflict-Safe Destination Names

The organizer must not blindly overwrite an existing file. A common strategy is to add a counter before the suffix:

| Existing Destination | Safe Candidate |
|---|---|
| `documents/invoice.pdf` | `documents/invoice-1.pdf` |
| `documents/invoice-1.pdf` | `documents/invoice-2.pdf` |
| `images/photo.jpg` | `images/photo-1.jpg` |

Implementation idea:

```python
from pathlib import Path


def numbered_candidate(path: Path, counter: int) -> Path:
    return path.with_name(f"{path.stem}-{counter}{path.suffix}")
```

When you implement `unique_destination()`, keep the loop small and readable:

- Start with the original destination.
- If it does not exist, return it.
- Otherwise try numbered candidates.
- Stop as soon as a candidate is unused.

This is still not a perfect guarantee in a folder being changed by another process at the same time. That race condition is acceptable for this beginner capstone if you explain it honestly. Later concurrency lessons will teach stronger patterns.

## 🧾 Privacy-Safe Reporting

The preview should be useful without dumping unnecessary private path information. Full paths can reveal usernames, client names, project names, or company folder structure.

Prefer relative display names when possible:

```python
from pathlib import Path


def display_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name
```

Example preview:

```text
DRY RUN - no files moved
invoice.pdf -> documents/invoice.pdf
photo.jpg -> images/photo.jpg
notes.txt -> text/notes.txt

Planned moves: 3
Run again with --apply to move files.
```

Avoid printing dramatic output. A calm preview is easier to scan and easier to paste into a bug report.

## 🧭 CLI Responsibilities

`organizer/cli.py` should:

1. Parse arguments.
2. Validate source and output choices.
3. Ask the planner for a move plan.
4. Print a readable preview.
5. Apply the plan only when `--apply` is present.
6. Return a short status code.

Example parser shape:

```python
import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-organizer",
        description="Preview and optionally apply safe file organization rules.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("organized"))
    parser.add_argument("--apply", action="store_true")
    return parser
```

Python 3.14 adds `suggest_on_error` and `color` options to `argparse.ArgumentParser`. In course examples, `color=False` keeps help output predictable in screenshots, terminals, and automated checks.

Keep the program entry point thin:

```python
def main() -> None:
    raise SystemExit(run())
```

That pattern lets tests call `run(argv)` directly without launching a separate process.

## 🚦 Exit Codes

Exit codes are small numbers that tell the operating system whether the command worked.

| Code | Meaning For This Project |
|---:|---|
| `0` | Preview or apply completed successfully. |
| `1` | Validation failed or a planned file move could not be completed. |
| `2` | Argument parsing failed. `argparse` commonly uses this for CLI usage errors. |

Do not invent many exit codes in a beginner project. A small, documented set is easier to test and explain.

## 🔐 Safety Checklist

| Check | Why It Matters |
|---|---|
| Source exists and is a folder | Prevents confusing crashes. |
| Output is clearly printed | User can catch the wrong destination. |
| Dry-run is default | Prevents accidental changes. |
| `--apply` is explicit | User consents to file moves. |
| Existing files are not overwritten blindly | Protects data. |
| Tests use temporary folders | Avoids damaging real files. |
| No shell command strings | Avoids command injection and quoting bugs. |
| No real private sample data | Keeps the portfolio safe to publish. |
| Exceptions are handled narrowly | Prevents hiding real defects. |

### Apply Boundary

When `--apply` is present, the program may create destination folders and move files. It should not delete files, recursively walk unknown folders, upload anything, or run shell commands.

If a move fails, report the failure and return a non-zero status. Do not pretend the whole operation succeeded.

## ⚠️ Common Mistakes

- Moving files during preview mode.
- Calling `Path.move()` before printing the plan.
- Using the real Downloads folder while testing.
- Hiding all exceptions with broad `except Exception` blocks.
- Creating destination folders only sometimes.
- Forgetting uppercase extensions such as `.JPG`.
- Writing tests only after the whole program is finished.
- Printing full private paths in output that may be shared.
- Letting `cli.py` contain all category and path-planning logic.
- Adding recursion before the non-recursive version is reliable.

## 🧪 Suggested Tests

| Test | Expected Behavior |
|---|---|
| `test_pdf_is_document` | `.pdf` maps to `documents`. |
| `test_unknown_extension_is_other` | Unknown suffix maps to `other`. |
| `test_uppercase_extension_is_supported` | `.JPG` maps to `images`. |
| `test_unique_destination_adds_counter` | Existing `a.txt` produces `a-1.txt`. |
| `test_build_plan_skips_folders` | Folders are not planned as file moves. |
| `test_preview_does_not_move_files` | Dry-run output leaves files in place. |
| `test_apply_moves_inside_temp_workspace` | Apply mode moves only test fixture files. |

Run tests from the project root:

```powershell
python -m unittest
```

### Test Fixture Sketch

Use temporary folders or workspace-local test fixtures. The exact test code is your job, but the fixture setup should look like this:

```python
from pathlib import Path
from tempfile import TemporaryDirectory


def make_file(path: Path, text: str = "sample") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


with TemporaryDirectory() as temporary_name:
    workspace = Path(temporary_name)
    source = workspace / "source"
    output = workspace / "organized"
    make_file(source / "invoice.pdf")
```

Tests should prove behavior, not implementation trivia. For example, it is useful to assert that the plan contains `documents/invoice.pdf`. It is less useful to assert that a helper variable had a specific name.

## 🧯 Debugging Guide

When the capstone fails, debug in layers.

| Symptom | Likely Layer | First Check |
|---|---|---|
| CLI says an argument is missing | Parser | Run `python -m organizer.cli --help`. |
| A file maps to `other` unexpectedly | Planner | Print or test `path.suffix.lower()`. |
| Preview shows different order each run | Planner | Sort directory entries before planning. |
| Files move during preview | CLI/applier boundary | Confirm `apply_plan()` is only called under `--apply`. |
| Tests pass but real run fails | Documentation/setup | Confirm the command is run from the project root. |
| Existing files are overwritten | Conflict logic | Test `unique_destination()` with existing candidates. |

Debugging is not random guessing. Change one layer at a time and keep the test fixture small.

## 🧼 Clean-Code Lens

- Keep category data in one obvious place.
- Keep pure planning logic separate from file moves.
- Make the CLI thin; it should orchestrate, not calculate everything.
- Use small functions named after actions.
- Prefer readable `Path` operations.
- Print clear summaries without exposing unnecessary private paths in shared logs.
- Treat file-moving code as reliability-sensitive.
- Return status codes from `run(argv)` instead of calling `sys.exit()` deep inside helper functions.
- Use explicit UTF-8 when reading or writing text fixtures.
- Keep tests independent; one test should not depend on files created by another test.

## 🧑‍💼 Professional Review Rubric

Use this rubric before you call the capstone finished.

| Level | Evidence |
|---|---|
| Needs work | The program works only from one folder, has no tests, or moves files during preview. |
| Basic | The CLI previews and applies, but most logic lives in one file or tests are shallow. |
| Solid | Planner, CLI, reporting, and tests are separated; dry-run is default; conflicts are handled. |
| Portfolio-ready | README is clear, tests cover edge cases, output is privacy-aware, and failure behavior is documented. |

For a portfolio, "portfolio-ready" does not mean perfect. It means the project communicates careful thinking and can be reviewed without guessing how it works.

## 🧠 Design Review Questions

Ask these before adding features:

1. Would this change make accidental file movement more likely?
2. Can I test the decision without changing real files?
3. Does the output reveal more path information than the user needs?
4. Would a new learner know where to change category rules?
5. Does this feature belong in Month 02, or is it better saved for a later version?

These questions prevent feature creep. Professional projects are often improved by saying "not yet" to a distracting idea.

## 💡 Reminder

A capstone is not finished when it "works once." It is finished when another learner can set it up, run it safely, understand the files, and trust the tests.

## 🧪 Practice Tasks

1. Build the project layout with `organizer/`, `tests/`, `sample_files/`, and `README.md`.
2. Implement category mapping and tests for known, unknown, and uppercase extensions.
3. Implement source validation and write tests for missing paths and non-folder paths.
4. Implement plan generation and dry-run printing without moving files.
5. Add conflict-safe destination naming and test numbered candidates.
6. Implement `--apply` only after dry-run output and tests work.
7. Add CLI tests for preview and apply behavior using temporary folders.
8. Write a project `README.md` with setup, preview, apply, test commands, and safety notes.
9. Review the project with the rubric and write three improvements for a future version.

## ✅ Knowledge Check

1. Why should dry-run mode be the default for this project?
2. Which module should know about command-line arguments?
3. Which module should contain category and destination planning?
4. Why should tests use temporary directories or isolated fixtures?
5. What professional habit does conflict-safe naming demonstrate?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: organizer package, tests folder, sample files, README
END

TASK 2
BEGIN
  CONSIDER: mapping, suffix lower, unittest, known and unknown extensions
END

TASK 3
BEGIN
  CONSIDER: exists, is_dir, ValueError, focused validation tests
END

TASK 4
BEGIN
  CONSIDER: PlannedMove, source, destination, preview, no file changes
END

TASK 5
BEGIN
  CONSIDER: exists check, numbered candidate, no blind overwrite
END

TASK 6
BEGIN
  CONSIDER: argparse flag, preview first, create destination folders, move call
END

TASK 7
BEGIN
  CONSIDER: run argv, temporary workspace, status code, no real folders
END

TASK 8
BEGIN
  CONSIDER: setup commands, python -m organizer.cli, --apply warning, python -m unittest
END

TASK 9
BEGIN
  CONSIDER: rubric, safety, tests, documentation, future scope
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: safety default, cli module, planner module, isolated tests, data protection
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)

## 🧭 Takeaways

- The Month 02 capstone turns beginner scripts into a small project.
- Dry-run-first design protects users.
- A structured plan is easier to test than printed text.
- Separate modules make code easier to test, review, and maintain.
- Filesystem automation needs security and reliability discipline.
- A polished beginner project can still model professional engineering habits.
