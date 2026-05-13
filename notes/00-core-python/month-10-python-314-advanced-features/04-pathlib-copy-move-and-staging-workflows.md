# 04 - pathlib Copy, Move, and Staging Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the new Python 3.14 `Path.copy()`, `Path.copy_into()`, `Path.move()`, and `Path.move_into()` helpers.
- Design a safe staging workflow for generated files.
- Choose an explicit overwrite policy.
- Handle symlink and metadata decisions carefully.
- Test file movement without touching important user data.

## 🧠 Layman Explanation

Moving generated reports is like packing finished documents. You do not want to write directly into the final archive folder while the report is still being built. A safer workflow is to write into a staging area, verify the result, then copy or move the finished file into its destination.

Python 3.14 adds more object-oriented file copy and move helpers to `pathlib`. That means a `Path` object can now express more of the workflow directly: "copy this path there" or "move this path into that folder."

> Mental model: staging separates "still being built" from "ready to publish."

## 🌍 Why This Matters

Report tools, backup scripts, release builders, and data exports all move files around. Mistakes can cause:

- Overwritten reports.
- Partial files in archive folders.
- Broken symlink behavior.
- Lost metadata.
- Confusing relative-path bugs.
- Accidental movement outside the intended workspace.

Professional file workflows make policy explicit. A user should know whether a command overwrites, refuses, stages, copies, moves, or leaves the original in place.

## 📚 Concept Walkthrough

| Method | Plain Meaning | Professional Use |
|---|---|---|
| `Path.copy(target)` | Copy file or directory tree to a target path | Archive a generated report without deleting the original |
| `Path.copy_into(target_dir)` | Copy into an existing directory | Put outputs into a known archive folder |
| `Path.move(target)` | Move file or directory tree to a target path | Promote staged output to final location |
| `Path.move_into(target_dir)` | Move into an existing directory | Relocate completed output after validation |
| `preserve_metadata` | Preserve permissions and timestamps where supported | Audit or release workflows |
| `follow_symlinks` | Decide whether to copy link targets or links | Security and reproducibility policy |

## 💻 Safe Destination Validation

Start with destination policy before calling copy or move:

```python
from pathlib import Path


class DestinationExistsError(Exception):
    """Raised when a safe file workflow refuses to overwrite output."""


def resolve_output_path(output_dir: Path, file_name: str) -> Path:
    if not file_name or "/" in file_name or "\\" in file_name:
        raise ValueError("file_name must be a simple file name")

    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / file_name

    if destination.exists():
        raise DestinationExistsError(f"Refusing to overwrite: {destination.name}")

    return destination
```

The function rejects path separators so a caller cannot pass `../../private.txt` as a "file name." It also refuses overwrites by default.

## 💻 Copying a Finished Report

Use `Path.copy()` after validation:

```python
def copy_report_to_archive(source: Path, archive_dir: Path) -> Path:
    if not source.is_file():
        raise FileNotFoundError(f"Report file not found: {source}")

    destination = resolve_output_path(archive_dir, source.name)
    return source.copy(
        destination,
        follow_symlinks=True,
        preserve_metadata=True,
    )
```

This function documents three important decisions:

- The source must be a file.
- Existing destination files are not overwritten.
- Symlink targets are copied, and metadata preservation is requested.

## 💻 Promoting a Staged File

Use `Path.move()` when the staged file should become the final file:

```python
def promote_staged_report(staged_file: Path, final_dir: Path) -> Path:
    if not staged_file.is_file():
        raise FileNotFoundError(f"Staged report missing: {staged_file}")

    destination = resolve_output_path(final_dir, staged_file.name)
    return staged_file.move(destination)
```

Move operations need the same careful policy as copy operations. A move changes the original location, so test with temporary directories before using real user data.

## 🔐 Filesystem Safety Rules

| Risk | Safer Habit |
|---|---|
| User controls full output path | Accept a simple file name and combine it with a trusted directory |
| Existing report is overwritten | Refuse by default or require an explicit `--overwrite` flag |
| Partial report appears final | Write to staging first, then move after validation |
| Symlink points outside workspace | Decide `follow_symlinks` policy and test it |
| Relative paths behave unexpectedly | Resolve trusted base directories early |
| Error message leaks private paths | Show concise names in user-facing output |

## ⚠️ Common Mistakes

- Calling copy or move before validating the destination.
- Assuming `Path.copy()` never replaces files.
- Using user input as a full destination path without checking it.
- Writing directly to the archive folder before report generation is complete.
- Ignoring symlink behavior.
- Testing only on one operating system and assuming path rules are identical everywhere.

## 💡 Reminder

Copy and move helpers reduce boilerplate. They do not choose your overwrite, staging, symlink, or privacy policy for you.

## 🧼 Clean-Code Lens

- Keep path validation separate from copy and move calls.
- Name exceptions after the policy they represent.
- Refuse overwrites unless the command explicitly says otherwise.
- Use temporary directories in tests.
- Keep user-facing errors clear but not overly revealing.
- Document whether outputs are copied or moved.

## 🧪 Practice Tasks

1. Add an `overwrite: bool` parameter to `resolve_output_path()`.
2. Write tests for a simple file name, an empty file name, and a file name containing path separators.
3. Write a function that copies a finished report into an existing archive directory using `copy_into()`.
4. Write a note explaining when `copy` is safer than `move`.
5. Design a staging layout for `safereport` with `staging/`, `reports/`, and `archives/` folders.

## ✅ Knowledge Check

1. Why should generated reports be staged before final publishing?
2. What does `Path.copy()` return?
3. Why should overwrite behavior be explicit?
4. What is one security risk with user-controlled file paths?
5. Why should file movement tests use temporary directories?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: destination.exists, overwrite flag, refusal by default
END

TASK 2
BEGIN
  CONSIDER: ValueError, DestinationExistsError, simple names only
END

TASK 3
BEGIN
  CONSIDER: existing target_dir, Path.copy_into, returned Path
END

TASK 4
BEGIN
  CONSIDER: keep original, audit trail, retry safety, destructive move
END

TASK 5
BEGIN
  CONSIDER: temporary build area, final reports, compressed archives
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: partial files, returned Path, overwrite policy, traversal, temp dirs
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 What’s New: `pathlib`](https://docs.python.org/3.14/whatsnew/3.14.html#pathlib)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Python 3.14 adds direct `Path` copy and move helpers.
- Staging protects users from partial or corrupted final files.
- Overwrite, symlink, and metadata behavior are design decisions.
- User-provided file names need validation.
- Temporary directories make file workflow tests safer and repeatable.

