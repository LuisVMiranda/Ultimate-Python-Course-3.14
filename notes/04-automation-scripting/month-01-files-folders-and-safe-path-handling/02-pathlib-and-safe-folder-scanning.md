# 02 - Pathlib and Safe Folder Scanning

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `pathlib.Path` to represent filesystem locations.
- Validate that a selected folder exists and is inside an allowed workspace.
- Scan only direct files when recursion is not intended.
- Explain why user-provided paths need security review.
- Build folder-scanning code that is clear enough to test.

## 🧠 Layman Explanation

A path is an address for a file or folder. Just as a street address can point to the wrong building, a filesystem path can point to the wrong folder, a file instead of a folder, or a location your script should not touch.

`pathlib.Path` lets Python work with paths as objects instead of fragile strings.

> Key mental model: treat every path from a user as a request, not as permission.

## 🌍 Why This Matters

Most automation scripts accept paths from people, settings files, environment variables, or command-line arguments. That makes path handling a cybersecurity concern, not just a convenience.

| Path Question | Why It Matters |
|---|---|
| Does it exist? | The script should fail clearly when the user mistypes a folder. |
| Is it a folder? | A file organizer should not scan a single document as if it were a folder. |
| Is it inside the allowed workspace? | The script should not accidentally reorganize the user's entire home directory. |
| Is recursion intended? | Deep scans can touch far more files than expected. |
| Are links handled intentionally? | Symlinks and junctions can point outside the visible folder. |

## 📚 Concept Walkthrough

| `Path` Feature | Meaning | Example Use |
|---|---|---|
| `/` operator | Joins path parts | `base / "incoming"` |
| `.exists()` | Checks whether the path currently exists | Friendly validation |
| `.is_dir()` | Checks whether the path is a directory | Folder-only scripts |
| `.iterdir()` | Lists direct children | Non-recursive scanning |
| `.resolve()` | Produces an absolute normalized path | Boundary checks |
| `.suffix` | Reads the final extension | Categorizing files |

Python 3.14's `pathlib` also includes copy and move helpers such as `Path.copy()`, `Path.copy_into()`, `Path.move()`, and `Path.move_into()`. You will still see `shutil` in many existing automation scripts, so this month names both.

## 💻 Code Example

This example validates that a source folder is inside an allowed workspace before scanning it.

```python
from __future__ import annotations

import shutil
import unittest
from pathlib import Path


def resolve_inside(path: Path, allowed_root: Path) -> Path:
    root = allowed_root.resolve()
    resolved = path.resolve()

    if resolved != root and root not in resolved.parents:
        raise ValueError(f"Path is outside the allowed workspace: {resolved}")
    return resolved


def validated_folder(folder: Path, allowed_root: Path) -> Path:
    resolved = resolve_inside(folder, allowed_root)
    if not resolved.exists():
        raise FileNotFoundError(f"Folder does not exist: {resolved}")
    if not resolved.is_dir():
        raise NotADirectoryError(f"Expected a folder: {resolved}")
    return resolved


def scan_direct_files(folder: Path, allowed_root: Path) -> list[Path]:
    safe_folder = validated_folder(folder, allowed_root)
    return sorted(
        [path for path in safe_folder.iterdir() if path.is_file()],
        key=lambda item: item.name.lower(),
    )


class SafeScanningTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l02"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        self.incoming = self.workspace / "incoming"
        self.incoming.mkdir()
        (self.incoming / "budget.csv").write_text("team,total\nops,10\n", encoding="utf-8")
        (self.incoming / "photo.JPG").write_text("fake image", encoding="utf-8")
        (self.incoming / "nested").mkdir()

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_scan_direct_files_inside_workspace(self) -> None:
        files = scan_direct_files(self.incoming, self.workspace)
        self.assertEqual(["budget.csv", "photo.JPG"], [path.name for path in files])

    def test_rejects_outside_workspace(self) -> None:
        outside = self.workspace.resolve().parent
        with self.assertRaisesRegex(ValueError, "outside"):
            scan_direct_files(outside, self.workspace)


if __name__ == "__main__":
    unittest.main()
```

The `resolve_inside()` check gives the script a boundary. It does not make every filesystem risk disappear, but it prevents a common beginner mistake: accepting any path and immediately scanning it.

## ⚠️ Common Mistakes

- Joining path strings manually with `/` or `\\` instead of using `Path`.
- Assuming `Path("folder")` points where the user thinks it points.
- Calling `.resolve()` only after destructive work has already started.
- Recursing through subfolders without making that behavior explicit.
- Letting a configuration file point outside the intended automation workspace.
- Treating symbolic links, shortcuts, or junctions as ordinary folders without a policy.

## 💡 Reminder

Path validation is not about distrusting users. It is about protecting users from accidents and protecting scripts from unclear instructions.

## 🧼 Clean-Code Lens

- Put boundary checks in one small function.
- Return resolved `Path` objects after validation.
- Keep scanning non-recursive unless the function name clearly says otherwise.
- Make the allowed root an explicit argument.
- Raise specific exceptions so command-line wrappers can print helpful messages.

## 🧪 Practice Tasks

1. Add a test for a path that exists but is a file.
2. Add an `allow_empty` argument that rejects empty source folders when `False`.
3. Modify the scanner to skip hidden files whose names start with `.`.
4. Write a separate `scan_recursive_files()` function and name it clearly.
5. Add a short README note explaining the allowed workspace boundary.

## ✅ Knowledge Check

1. Why is `Path` safer and clearer than manual path strings?
2. What does the allowed-root check prevent?
3. Why should recursion be explicit?
4. Why should path validation raise specific exceptions?
5. What special path types require an intentional policy?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: object paths, workspace boundary, controlled scan depth, clear failures, links and junctions
END

PRACTICE
BEGIN
  EXTEND: file-path failure, allow_empty flag, hidden-file filter, recursive function, README boundary
  WATCH: keep side effects out of scanning
END
```

## 🔗 Resources

- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `os.path` documentation](https://docs.python.org/3.14/library/os.path.html)
- [Python 3.14 File and Directory Access documentation](https://docs.python.org/3.14/library/filesys.html)

## 🧭 Takeaways

- `pathlib.Path` makes path code readable and testable.
- User-provided paths need boundaries.
- Direct scanning is safer than accidental recursion.
- Resolved paths help compare locations clearly.
- Safe automation names its assumptions.

