# 02 - Paths, Permissions, Ownership, And Metadata

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Read filesystem metadata with `Path.stat()` and `Path.lstat()`.
- Explain file type, size, permissions, owner, group, and modification time.
- Interpret permission bits without changing them.
- Handle platform differences when owner or group lookup is unavailable.
- Produce a safe metadata record for an audit report.

## ðŸ§  Layman Explanation

A file is not only its contents. It also has a label attached to it. The label says what kind of thing it is, how large it is, when it changed, and who owns it. On a server, that label can be just as important as the file contents.

Permissions are part of the label. They answer questions such as "Can the owner read this?", "Can the group write this?", and "Can anyone execute this?" A DevOps script should first learn to read these labels before trying to repair anything.

> Mental model: metadata is the file's inspection tag; do not fix the machine until you can read the tag accurately.

## ðŸŒ Why This Matters

Server audits often ask simple but important questions:

- Are application logs growing too large?
- Are private configuration files readable by too many users?
- Did a deployment create files owned by the wrong account?
- Are executable scripts marked executable?
- Did a file change recently enough to explain a failure?

Python can answer these questions with standard-library tools. The safe habit is to collect metadata into structured records and leave remediation for a later reviewed step.

## ðŸ“š Concept Walkthrough

| Metadata | Python Tool | Why It Matters |
|---|---|---|
| File type | `stat.S_ISREG`, `stat.S_ISDIR`, `Path.is_symlink()` | Separates regular files, directories, and links. |
| Size | `st_size` | Helps find oversized logs or artifacts. |
| Permissions | `stat.filemode`, `stat.S_IMODE` | Shows read/write/execute access. |
| Owner | `Path.owner()` | Helps detect wrong deployment users. |
| Group | `Path.group()` | Helps detect wrong team access. |
| Modified time | `st_mtime` | Helps correlate changes with incidents. |

On Windows, owner and group behavior differs from Unix-like systems. Good audit code records `"unknown"` or `"unsupported"` instead of crashing when a platform cannot provide the same answer.

## ðŸ’» Code Example

This example reads metadata for a single path and formats permission details without applying changes.

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import stat
import unittest


@dataclass(frozen=True)
class MetadataRecord:
    path: str
    kind: str
    size_bytes: int
    permission_text: str
    permission_octal: str
    owner: str
    group: str
    modified_timestamp: float
    is_symlink: bool


def safe_owner(path: Path) -> str:
    try:
        return path.owner()
    except (KeyError, NotImplementedError, OSError):
        return "unknown"
    except Exception:
        return "unsupported"


def safe_group(path: Path) -> str:
    try:
        return path.group()
    except (KeyError, NotImplementedError, OSError):
        return "unknown"
    except Exception:
        return "unsupported"


def classify_kind(mode: int) -> str:
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "file"
    if stat.S_ISLNK(mode):
        return "symlink"
    return "other"


def collect_metadata(path: Path) -> MetadataRecord:
    info = path.lstat()
    permissions = stat.S_IMODE(info.st_mode)
    return MetadataRecord(
        path=str(path),
        kind=classify_kind(info.st_mode),
        size_bytes=info.st_size,
        permission_text=stat.filemode(info.st_mode),
        permission_octal=oct(permissions),
        owner=safe_owner(path),
        group=safe_group(path),
        modified_timestamp=info.st_mtime,
        is_symlink=path.is_symlink(),
    )


class MetadataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("server-audit-metadata-lab")
        self.root.mkdir(exist_ok=True)
        self.file_path = self.root / "app.log"
        self.file_path.write_text("startup ok\n", encoding="utf-8")

    def test_collects_file_metadata(self) -> None:
        record = collect_metadata(self.file_path)
        self.assertEqual(record.kind, "file")
        self.assertGreater(record.size_bytes, 0)
        self.assertTrue(record.permission_octal.startswith("0o"))

    def test_collects_directory_metadata(self) -> None:
        record = collect_metadata(self.root)
        self.assertEqual(record.kind, "directory")

    def test_record_is_json_ready(self) -> None:
        record = collect_metadata(self.file_path)
        payload = json.dumps(asdict(record), sort_keys=True)
        self.assertIn("permission_text", payload)


if __name__ == "__main__":
    unittest.main()
```

## âš ï¸ Common Mistakes

| Mistake | Why It Causes Trouble | Safer Habit |
|---|---|---|
| Calling `chmod()` during inspection | The audit changes the evidence. | Read metadata first; plan changes separately. |
| Assuming `owner()` works everywhere | Platform support differs. | Catch lookup failures and record fallback text. |
| Treating symlinks like normal files | Links can point outside expected scope. | Use `lstat()` and record `is_symlink`. |
| Logging full private paths carelessly | Reports can expose usernames or project names. | Keep reports internal and avoid secrets in paths. |

## ðŸ’¡ Reminder

An audit report should describe what exists. A remediation plan should describe what could change. Keep those phases separate.

## ðŸ§¼ Clean-Code Lens

- Use a dataclass for metadata so report fields stay consistent.
- Keep owner and group lookup in small helper functions.
- Prefer `lstat()` when link identity matters.
- Store permission data in both text and octal forms.
- Avoid broad exception handling unless it turns platform differences into explicit report values.

## ðŸ§ª Practice Tasks

1. Add a `changed_recently` field that compares `st_mtime` with a supplied timestamp.
2. Write a function that returns `"private"`, `"shared"`, or `"open"` based on permission bits.
3. Create tests for a file, a directory, and a missing path error.

## âœ… Knowledge Check

1. What is filesystem metadata?
2. Why is `lstat()` useful when symlinks matter?
3. What does permission octal notation represent?
4. Why should owner and group lookup failures not crash a cross-platform audit?
5. Why should an audit avoid changing permissions automatically?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: st_mtime, supplied cutoff, boolean field
END

TASK 2
BEGIN
  CONSIDER: stat.S_IMODE, owner/group/other bits, classification names
END

TASK 3
BEGIN
  CONSIDER: file fixture, directory fixture, FileNotFoundError expectation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: file label, symlink itself, permission bits, platform differences, read-only evidence
END
```

## ðŸ”— Resources

- [Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 stat documentation](https://docs.python.org/3.14/library/stat.html)
- [Python 3.14 os documentation: files and directories](https://docs.python.org/3.14/library/os.html#files-and-directories)

## ðŸ§­ Takeaways

- Metadata helps explain server state without reading file contents.
- Permissions and ownership are audit evidence.
- Symlinks deserve explicit handling.
- Read-only inspection is the first professional filesystem habit.
