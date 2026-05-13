# 02 - Safe File Discovery and Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Discover files inside one approved workspace.
- Use suffix allowlists to avoid scanning unrelated data.
- Prevent path traversal from escaping the workspace.
- Limit file count and file size for safer runtime behavior.
- Explain why file discovery is a security boundary.

## 🧠 Layman Explanation

Before checking a file, you need to decide which files are allowed to be checked. That is like telling a warehouse worker, "Only inspect boxes on this shelf with these labels." Without that rule, the worker may wander into private offices or unsafe areas.

File discovery is the same. A defensive script should know its shelf: one workspace, approved file types, and clear size limits.

> Mental model: safe discovery is choosing the inspection shelf before opening any boxes.

## 🌍 Why This Matters

Many security bugs start with "the code accepted a path." Attackers and accidents can supply `../`, absolute paths, symbolic links, huge files, or surprise extensions. Even a local training tool should model better habits: resolve paths, keep them under the approved root, and cap the amount of work.

In real jobs, this protects privacy, keeps tools responsive, and avoids accidental review of files that were not part of the assignment.

## 📚 Concept Walkthrough

| Boundary | Question | Example Rule |
|---|---|---|
| Root folder | Where may the tool look? | `workspace/` only |
| Relative path | How is a user path interpreted? | Resolve it under the root |
| Suffix | Which file types are in scope? | `.py`, `.txt`, `.json` |
| File size | How large is too large for this tool? | Skip over 1 MB in a beginner example |
| File count | How much work is allowed? | Stop after 100 files |

The goal is not to distrust learners. The goal is to make safety automatic, so the tool behaves well even when given strange input.

## 💻 Code Example

```python
from __future__ import annotations

import shutil
import unittest
from pathlib import Path


ALLOWED_SUFFIXES = {".py", ".txt", ".json"}
MAX_FILE_SIZE = 1_000_000
MAX_FILES = 100


def resolve_inside(root: Path, user_value: str) -> Path:
    base = root.resolve()
    target = (base / user_value).resolve()
    if target != base and base not in target.parents:
        raise ValueError(f"path escapes workspace: {user_value}")
    return target


def discover_files(root: Path) -> list[Path]:
    base = root.resolve()
    results: list[Path] = []

    for path in sorted(base.rglob("*")):
        if len(results) >= MAX_FILES:
            raise RuntimeError("file limit reached; narrow the workspace")
        if not path.is_file():
            continue
        resolved = path.resolve()
        if base not in resolved.parents:
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_FILE_SIZE:
            continue
        results.append(resolved)

    return results


class SafeDiscoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson02")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "app.py").write_text("print('safe')\n", encoding="utf-8")
        (self.workspace / "notes.txt").write_text("review me\n", encoding="utf-8")
        (self.workspace / "private.bin").write_bytes(b"binary data")

    def test_discovers_only_allowed_suffixes(self) -> None:
        names = [path.name for path in discover_files(self.workspace)]
        self.assertEqual(names, ["app.py", "notes.txt"])

    def test_rejects_path_traversal(self) -> None:
        with self.assertRaises(ValueError):
            resolve_inside(self.workspace, "../outside.txt")

    def test_accepts_nested_relative_file(self) -> None:
        nested = self.workspace / "config"
        nested.mkdir()
        (nested / "service.json").write_text("{}", encoding="utf-8")
        resolved = resolve_inside(self.workspace, "config/service.json")
        self.assertTrue(resolved.is_file())


if __name__ == "__main__":
    unittest.main()
```

This code does not follow user-provided paths outside the workspace. It also avoids scanning every file type.

## ⚠️ Common Mistakes

| Mistake | Risk | Safer Choice |
|---|---|---|
| Joining strings like `"root/" + name` | Easy to miss path tricks | Use `Path` and `resolve()` |
| Allowing all suffixes | May process private or huge files | Use a clear suffix allowlist |
| No file limit | Tool can become slow or noisy | Set a maximum and ask for narrower scope |
| No size limit | Large files can waste time or memory | Skip or report oversized files |
| Treating skipped files as clean | Skipped means not reviewed | Report skipped counts in later tools |

## 💡 Reminder

A file outside the approved workspace is not "almost okay." It is out of scope.

## 🧼 Clean-Code Lens

- Keep path resolution in one helper.
- Use constants for suffix, size, and count limits.
- Return paths, not printed strings, so callers can test behavior.
- Sort discovery output for stable reports.
- Treat skipped files as a reporting category in larger tools.

## 🧪 Practice Tasks

1. Add `.md` to the allowlist and explain when that is appropriate.
2. Add a skipped-file counter for disallowed suffixes.
3. Add a test for a file larger than `MAX_FILE_SIZE`.
4. Add a `max_files` function parameter instead of using only the constant.
5. Write a short ethical scope note for a teammate.

## ✅ Knowledge Check

1. Why should file discovery start from one approved root?
2. What does a suffix allowlist prevent?
3. Why is `resolve()` useful before comparing paths?
4. Why should oversized files be skipped or handled explicitly?
5. Why is a skipped file not the same as a clean file?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: markdown scope, skipped counters, size tests, configurable limits, ethical note
  WATCH: skipped does not mean safe
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: authorization, narrowed file types, normalized absolute path, bounded work, not reviewed
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Path Traversal](https://owasp.org/www-community/attacks/Path_Traversal)

## 🧭 Takeaways

- Discovery rules are security rules.
- A workspace boundary protects privacy and scope.
- Allowlisted suffixes make the tool easier to reason about.
- Limits prevent beginner tools from becoming noisy or expensive.
- Stable discovery output makes reports and tests easier to trust.

