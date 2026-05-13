# Tested File Organizer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small tested file organizer.
- Combine file input, output, CLI, and edge-case tests.
- Default to dry-run behavior.
- Avoid overwriting existing files.
- Keep the workflow local-only, fictional, and privacy-safe.

## 🧠 Layman Explanation

This capstone is a careful version of a common beginner project: organize files by type. The professional difference is safety. The program plans before moving, skips risky entries, refuses overwrites, and has tests that prove those promises.

The capstone works on a folder you provide. By default, it only previews what would happen. Applying changes requires an explicit `--apply` flag.

> Key mental model: the best file organizer is predictable before it is powerful.

## 🌍 Why This Matters

File organizers are practical, but they can be dangerous if they move real files without a plan. A job-ready developer treats local files as user data. That means dry-runs, overwrite checks, useful summaries, and tests around edge cases.

| Capstone Concern | Protected By |
|---|---|
| Accidental mutation | Dry-run default |
| Existing file loss | Destination-exists skip |
| Hidden/system-like files | Hidden-file skip |
| Folder recursion surprises | Directory skip |
| CLI misuse | Parser and exit-code tests |

## 📚 Concept Walkthrough

The capstone has five parts:

| Part | Responsibility |
|---|---|
| `bucket_for()` | Decide where a file belongs. |
| `plan_moves()` | Build a safe move plan and skip list. |
| `apply_moves()` | Move only planned files. |
| `main(arguments)` | Parse CLI arguments and print a summary. |
| Tests | Prove planning, applying, edge cases, and CLI behavior. |

The code is in one file for learning. In a portfolio project, you would split production code into `src/` and tests into `tests/`.

## 💻 Code Example: Tested File Organizer

Save this as `test_file_organizer_capstone.py`. Run it with `python test_file_organizer_capstone.py` or `pytest test_file_organizer_capstone.py`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from shutil import move

import pytest


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path


@dataclass(frozen=True)
class OrganizeResult:
    moves: list[PlannedMove]
    skipped: list[str]
    applied: bool


def bucket_for(path: Path) -> str | None:
    if path.is_dir():
        return None
    if path.name.startswith("."):
        return None
    suffix = path.suffix.lower().lstrip(".")
    return suffix if suffix else "no-extension"


def plan_moves(folder: Path, *, output_folder_name: str = "organized") -> OrganizeResult:
    if not folder.exists():
        raise FileNotFoundError(f"{folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")

    output_root = folder / output_folder_name
    moves: list[PlannedMove] = []
    skipped: list[str] = []

    for item in sorted(folder.iterdir(), key=lambda path: path.name.lower()):
        if item == output_root:
            skipped.append(f"{item.name}: output folder")
            continue
        bucket = bucket_for(item)
        if bucket is None:
            skipped.append(f"{item.name}: not an ordinary visible file")
            continue
        destination = output_root / bucket / item.name
        if destination.exists():
            skipped.append(f"{item.name}: destination exists")
            continue
        moves.append(PlannedMove(item, destination))

    return OrganizeResult(moves, skipped, False)


def apply_moves(result: OrganizeResult) -> OrganizeResult:
    for planned in result.moves:
        planned.destination.parent.mkdir(parents=True, exist_ok=True)
        move(str(planned.source), str(planned.destination))
    return OrganizeResult(result.moves, result.skipped, True)


def summarize(result: OrganizeResult) -> str:
    mode = "APPLIED" if result.applied else "DRY RUN"
    return f"{mode}: {len(result.moves)} move(s), {len(result.skipped)} skipped"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safely organize files by extension.")
    parser.add_argument("--folder", required=True, type=Path)
    parser.add_argument("--apply", action="store_true", help="Move files instead of previewing the plan.")
    return parser


def main(arguments: list[str]) -> int:
    parser = build_parser()
    namespace = parser.parse_args(arguments)
    try:
        planned = plan_moves(namespace.folder)
        result = apply_moves(planned) if namespace.apply else planned
    except (FileNotFoundError, NotADirectoryError, OSError) as error:
        print(f"error: {error}")
        return 2
    print(summarize(result))
    for skipped in result.skipped:
        print(f"skip: {skipped}")
    return 0


@pytest.fixture
def sample_downloads(tmp_path: Path) -> Path:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / "notes.TXT").write_text("follow up\n", encoding="utf-8")
    (tmp_path / "README").write_text("plain file\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")
    (tmp_path / "folder").mkdir()
    return tmp_path


def test_plan_moves_files_by_extension_without_applying(sample_downloads: Path) -> None:
    result = plan_moves(sample_downloads)

    assert summarize(result) == "DRY RUN: 3 move(s), 2 skipped"
    assert [move.destination.relative_to(sample_downloads).as_posix() for move in result.moves] == [
        "organized/csv/invoice.csv",
        "organized/txt/notes.TXT",
        "organized/no-extension/README",
    ]
    assert (sample_downloads / "invoice.csv").exists()
    assert (sample_downloads / "notes.TXT").exists()


def test_apply_moves_only_planned_files(sample_downloads: Path) -> None:
    result = apply_moves(plan_moves(sample_downloads))

    assert summarize(result) == "APPLIED: 3 move(s), 2 skipped"
    assert (sample_downloads / "organized" / "csv" / "invoice.csv").exists()
    assert (sample_downloads / "organized" / "txt" / "notes.TXT").exists()
    assert (sample_downloads / ".env").exists()
    assert (sample_downloads / "folder").is_dir()


def test_plan_skips_existing_destination(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("new\n", encoding="utf-8")
    existing = tmp_path / "organized" / "csv" / "invoice.csv"
    existing.parent.mkdir(parents=True)
    existing.write_text("old\n", encoding="utf-8")

    result = plan_moves(tmp_path)

    assert result.moves == []
    assert "invoice.csv: destination exists" in result.skipped
    assert existing.read_text(encoding="utf-8") == "old\n"


def test_main_defaults_to_dry_run(
    sample_downloads: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--folder", str(sample_downloads)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "DRY RUN" in captured.out
    assert (sample_downloads / "invoice.csv").exists()


def test_main_apply_moves_files(
    sample_downloads: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--folder", str(sample_downloads), "--apply"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "APPLIED" in captured.out
    assert (sample_downloads / "organized" / "csv" / "invoice.csv").exists()


def test_main_reports_missing_folder(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    exit_code = main(["--folder", str(tmp_path / "missing")])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "does not exist" in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This capstone touches real file operations only inside pytest temporary folders. It never scans the real Downloads folder unless a learner explicitly points the program at one outside the test environment.

## ⚠️ Common Mistakes

- Making `--apply` the default.
- Moving hidden files or directories without a specific rule.
- Overwriting an organized file because it already has the same name.
- Printing long local paths in every status line.
- Calling the program "tested" when only the happy path has tests.

## 💡 Reminder

A file organizer should earn trust through preview, clear skips, and tests before it touches important files.

## 🧼 Clean-Code Lens

- Keep the bucket rule small.
- Keep planning separate from applying.
- Return structured results for tests and future UI work.
- Use `argparse` only at the command boundary.
- Treat files as user data, even in local-only projects.

## 🧪 Practice Tasks

1. Add a `--output-folder` CLI option and test it.
2. Add a skip rule for files larger than a chosen size.
3. Add a test for a folder path that is actually a file.
4. Add a text report writer that records planned moves.
5. Split the capstone into `organizer.py` and `test_organizer.py` in a practice project.

## ✅ Knowledge Check

1. Which function keeps dry-run planning separate from applying?
2. Why does the capstone skip hidden files?
3. What prevents an existing organized file from being overwritten?
4. Why does `main()` return `2` for file-boundary errors?
5. Why is `tmp_path` important for this capstone?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: output folder option, large-file skip, file-instead-of-folder test, report writer
  REFACTOR: production module, test module
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: plan_moves, hidden/system-like data, destination exists, CLI error code, isolated filesystem
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: shutil](https://docs.python.org/3.14/library/shutil.html)
- [Official pytest documentation: tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html)
- [Official pytest documentation: capturing stdout/stderr](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html)

## 🧭 Takeaways

- A safe file organizer previews before applying.
- Tests should prove normal moves, skipped entries, overwrite protection, and CLI behavior.
- Temporary test folders let learners verify real file operations safely.
- File tools are user-data tools, so safety is part of quality.
