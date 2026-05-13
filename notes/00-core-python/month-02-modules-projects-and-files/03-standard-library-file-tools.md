# 03 - Standard Library File Tools

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pathlib.Path` to inspect files and folders.
- Explain when to use `Path`, `shutil`, JSON, and CSV.
- Build a safe file-move plan before changing files.
- Save a reviewable dry-run manifest.
- Avoid overwriting existing files accidentally.
- Recognize security, privacy, and reliability risks in filesystem scripts.

## 🧠 Layman Explanation

Working with files is like moving items in a shared office. You should look before moving, label boxes clearly, avoid throwing away someone else's work, and keep a list of what you plan to change.

Python's standard library gives you file tools. Your job as a developer is to use them carefully. The tool should inspect the room, write down the plan, show the plan to the user, and only then move anything.

> Mental model: file automation should plan first, explain clearly, and change only what the user explicitly approved.

## 🌍 Why This Matters

File automation is common in office work, data cleaning, finance, QA, media production, cybersecurity, and operations. A small script can save hours. A careless script can also lose important files in seconds.

This course teaches dry-run-first file handling because it is a professional safety habit. Before moving real files, show the plan and test the logic. That habit later applies to database migrations, cloud automation, deployment scripts, and batch jobs.

## 📚 Tool Map

| Tool | Use It For | Professional Question It Answers |
|---|---|---|
| `pathlib.Path` | Path objects, names, suffixes, status checks, reading, writing, copying, and moving | "What exactly is this path, and what operation am I about to perform?" |
| `shutil` | High-level file operations you will still see in older projects and cross-version scripts | "Do I need a copy or move helper that works in older Python versions too?" |
| `json` | Structured plan and audit records | "Can I save the dry-run plan so someone can review it later?" |
| `csv` | Spreadsheet-friendly inventories | "Can a non-programmer inspect this file list?" |
| `unittest` | Repeatable behavior checks | "Can I prove the planner works without touching my real folders?" |

Python 3.14 adds `Path.copy()`, `Path.copy_into()`, `Path.move()`, and `Path.move_into()`. Because this course targets Python 3.14, these methods can be used in capstone work. You will still see `shutil.copy2()` and `shutil.move()` in older codebases, so learn the idea behind both families: inspect first, plan next, apply last.

Two details matter for professional tools:

- `Path.exists()`, `Path.is_file()`, and `Path.is_dir()` are convenient checks, but in Python 3.14 they return `False` for many operating-system errors instead of explaining the exact reason. Use `Path.stat()` when a tool needs to distinguish "missing" from "permission denied" or another filesystem problem.
- File status can change between checking and acting. A plan reduces mistakes, but it does not magically remove race conditions. Later concurrency lessons will teach stronger patterns.

### Choosing The Right Operation

| Need | Prefer | Why |
|---|---|---|
| Build child paths | `folder / "name.txt"` | Avoids manual slash and backslash handling |
| Read a small text file | `path.read_text(encoding="utf-8")` | Keeps encoding explicit |
| Write a small text file | `path.write_text(text, encoding="utf-8")` | Clear and direct for beginner-sized examples |
| Copy in Python 3.14+ | `path.copy(target)` or `path.copy_into(folder)` | Path-centered and readable |
| Move in Python 3.14+ | `path.move(target)` or `path.move_into(folder)` | Path-centered and readable |
| Preserve metadata in older code | `shutil.copy2(source, target)` | Common before Python 3.14 `Path.copy()` |
| Explain a dry run | `json.dumps(plan_data, indent=2)` | Reviewable, testable, and log-friendly |

> Professional habit: decide whether you are reading, planning, copying, moving, or reporting. Do not mix all five decisions in one function.

## 💻 Inspecting A Folder

This example lists only regular files, not folders. It also avoids following symbolic links for the file check so the beginner project does not accidentally organize files outside the sample folder through a link.

```python
from pathlib import Path


def list_files(folder: Path) -> list[Path]:
    try:
        folder.stat()
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Folder does not exist: {folder}") from exc
    except OSError as exc:
        raise OSError(f"Cannot inspect folder: {folder}") from exc

    if not folder.is_dir(follow_symlinks=False):
        raise NotADirectoryError(f"Expected a real folder: {folder}")

    files: list[Path] = []
    for path in folder.iterdir():
        if path.is_file(follow_symlinks=False):
            files.append(path)
    return sorted(files, key=lambda path: path.name.lower())


def main() -> None:
    for path in list_files(Path("sample_files")):
        print(f"{path.name} -> {path.suffix.lower() or '[no extension]'}")


if __name__ == "__main__":
    main()
```

Notice the validation before reading the folder. Professional scripts fail with helpful messages instead of confusing tracebacks when the input path is wrong.

The `stat()` call is an intentional "prove I can inspect this folder" operation. In a larger tool, you might record `st_mtime` or permission information in a diagnostic report.

### Files, Directories, And Links

| Path Kind | Beginner Capstone Policy | Why |
|---|---|---|
| Regular file | Include in the plan | This is the safe first target |
| Directory | Skip | Moving nested folders needs separate rules |
| Symbolic link | Skip or report as unsupported | Links can point outside the folder |
| Missing path | Error before planning | The user probably gave the wrong input |
| Inaccessible path | Error with context | Hiding permission problems creates confusing tools |

## 🧭 Build A Move Plan

Do not move files while deciding where they go. First, build a plan that contains enough information for preview output, tests, and a JSON manifest.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str
    reason: str


def category_for(path: Path) -> str:
    categories = {
        ".pdf": "documents",
        ".docx": "documents",
        ".jpg": "images",
        ".jpeg": "images",
        ".png": "images",
        ".csv": "data",
        ".txt": "text",
    }
    return categories.get(path.suffix.lower(), "other")


def reason_for(path: Path, category: str) -> str:
    suffix = path.suffix.lower() or "[no extension]"
    if category == "other":
        return f"{suffix} has no specific category"
    return f"{suffix} maps to {category}"


def plan_move(path: Path, output_folder: Path) -> PlannedMove:
    category = category_for(path)
    destination = output_folder / category / path.name
    return PlannedMove(
        source=path,
        destination=destination,
        category=category,
        reason=reason_for(path, category),
    )
```

This function is testable because it returns information. It does not print, ask for input, or move files.

### Save A Reviewable Plan

A dry-run plan is more useful when it can be inspected later. JSON is a good beginner format because Python can write it without third-party packages and humans can still read it.

```python
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str
    reason: str


def plan_to_record(move: PlannedMove, root: Path) -> dict[str, str]:
    return {
        "source": move.source.relative_to(root).as_posix(),
        "destination": move.destination.as_posix(),
        "category": move.category,
        "reason": move.reason,
    }


def write_plan_manifest(plan: list[PlannedMove], root: Path, report_path: Path) -> None:
    records = [plan_to_record(move, root) for move in plan]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
```

This example stores relative source paths instead of full private computer paths. A report that says `invoice.pdf` is often enough. A report that exposes `C:\Users\Admin\Documents\ClientName\invoice.pdf` may leak private context if someone shares the file.

## ⚠️ Overwrite Safety

A file organizer should not blindly overwrite `documents/invoice.pdf` if that file already exists. One simple strategy is to create a new name.

```python
from pathlib import Path


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent

    counter = 1
    while True:
        candidate = parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1
```

This is still not perfect in every concurrent situation. Another process could create the same file after your check. Later in the course, you will learn stronger race-condition-safe patterns. For now, the important habit is to avoid intentional blind overwrites.

### Copy And Move Boundaries

Copying and moving are the dangerous part of the tool, so keep them behind a small function. The function should assume that planning and preview already happened.

```python
from pathlib import Path


def apply_move(source: Path, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(f"Destination already exists: {destination}")
    return source.move(destination)
```

In Python 3.14, `Path.move()` returns a new `Path` pointing at the destination. The explicit `exists()` check is still a teaching guard, not a perfect concurrency guarantee. A real production tool may need stronger open-or-create patterns, locks, backups, or transactional design depending on the risk.

Use `Path.copy()` when the original file should remain in place and `Path.move()` when the original file should be relocated. If you are supporting older Python versions, you will often see `shutil.copy2()` and `shutil.move()` instead.

### Preview Output Without Oversharing

Dry-run output should be useful without dumping more private path information than necessary.

```python
from pathlib import Path


def display_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def print_preview(plan: list[tuple[Path, Path]], root: Path) -> None:
    if not plan:
        print("No files to move.")
        return

    print("Planned moves:")
    for source, destination in plan:
        visible_source = display_path(source, root)
        visible_destination = display_path(destination, root)
        print(f"- {visible_source} -> {visible_destination}")
```

This keeps the preview readable for the learner and safer for screenshots, support tickets, or copied logs.

## 🔐 Security And Privacy Notes

Filesystem scripts deal with user-controlled paths and sometimes sensitive files.

| Risk | Example | Safer Habit |
|---|---|---|
| Wrong folder | User points at `C:\Users\Admin\Documents` by mistake | Print the selected folder and require explicit apply mode |
| Overwrite | Two files have the same name | Generate unique destinations |
| Data leak | Report prints private filenames in shared logs | Keep logs local and avoid exposing unnecessary paths |
| Symlink surprise | A path points somewhere unexpected | Start with normal files only; handle links intentionally later |
| Hidden destructive behavior | Script deletes or moves without preview | Dry-run first |
| Permission confusion | Script says a path "does not exist" when it is actually inaccessible | Use `stat()` when the exact reason matters |
| Boundary escape | Output folder is accidentally inside the source folder | Reject or warn about self-organizing loops |
| Backup confusion | User expects copy behavior but the tool moves files | Name commands and flags clearly |

### Design Review: Source And Output Folders

A file organizer should ask one more question before building a plan: is the output folder safely separated from the source scan?

```python
from pathlib import Path


def validate_output_folder(source: Path, output: Path) -> None:
    source_resolved = source.resolve()
    output_resolved = output.resolve()

    if output_resolved == source_resolved:
        raise ValueError("Output folder must not be the source folder.")

    if output_resolved.is_relative_to(source_resolved):
        raise ValueError("Output folder must not be inside the source folder.")
```

This prevents a common beginner bug: the script creates `organized/` inside the folder it is scanning, then starts seeing its own output as future input.

## 💡 Reminder

The safest file automation is boring: inspect, plan, preview, confirm, then change.

## 🧼 Clean-Code Lens

- Use `Path` objects instead of manual path strings.
- Validate folders before scanning.
- Keep planning separate from moving.
- Return data structures that tests can inspect.
- Treat file paths as untrusted input.
- Keep preview and report formatting separate from move logic.
- Store relative paths in shared reports when full paths are not needed.
- Use `stat()` for diagnostics when `exists()` and `is_file()` are too vague.
- Avoid broad `except Exception` blocks that hide real problems.

## ⚠️ Common Mistakes

- Moving files while still deciding where they should go.
- Treating `Path.exists()` as complete safety instead of a pre-check with race-condition limits.
- Logging full private paths in shared output.
- Forgetting that suffix matching should usually be case-insensitive.
- Creating destination folders only after the move has already started.
- Testing with a personal Downloads folder instead of a temporary sample folder.
- Using shell commands for file work when `pathlib` or `shutil` gives safer Python APIs.
- Letting the output folder live inside the source folder.
- Following symlinks accidentally when the tool only promised to handle normal files.
- Saving dry-run reports with full private computer paths by default.

## 🧪 Practice Tasks

1. Write a function that returns only `.pdf` files from a folder, skipping directories and symlinks.
2. Expand `category_for()` with categories for audio, video, archives, and Python source files.
3. Build a list of `PlannedMove` objects for every regular file in `sample_files/`.
4. Print a dry-run table with relative source paths and destination category paths.
5. Write a JSON manifest of the plan without full private source paths.
6. Add `validate_output_folder()` and reject output folders inside the source folder.
7. Add a note to your project `README.md` explaining that apply mode changes files.

## ✅ Knowledge Check

1. Why is `Path` usually clearer than building path strings manually?
2. Why should a file organizer build a plan before moving files?
3. What problem does `unique_destination()` reduce?
4. Why is checking `exists()` not a complete race-condition solution?
5. When should a tool use `stat()` instead of only `exists()` or `is_file()`?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Path.iterdir, is_file with follow_symlinks false, suffix lower, return list
END

TASK 2
BEGIN
  CONSIDER: extension mapping, lowercase, grouped categories, other fallback
END

TASK 3
BEGIN
  CONSIDER: loop over regular files, plan_move, output folder, list of dataclass values
END

TASK 4
BEGIN
  CONSIDER: no move call, readable columns, relative source, destination category
END

TASK 5
BEGIN
  CONSIDER: json records, relative_to, category, reason, report path
END

TASK 6
BEGIN
  CONSIDER: resolve, same folder, output inside source, clear ValueError
END

TASK 7
BEGIN
  CONSIDER: dry-run default, explicit apply flag, backup reminder
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: path operations, preview safety, overwrite avoidance, time-of-check gap, diagnostic detail
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 Tutorial: Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- `pathlib.Path` makes filesystem code more readable.
- Plan file changes before applying them.
- Dry-run output protects users from surprises.
- Avoid blind overwrites.
- Python 3.14 `Path.copy()` and `Path.move()` make file operations readable, but they still need safety boundaries.
- Use `stat()` when a professional tool needs clearer filesystem diagnostics than `exists()` can provide.
- File paths can contain private or risky information, so handle them carefully.
