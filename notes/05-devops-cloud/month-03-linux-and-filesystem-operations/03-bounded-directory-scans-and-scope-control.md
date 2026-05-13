# 03 - Bounded Directory Scans And Scope Control

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why filesystem scans need depth and entry limits.
- Walk a directory tree without following symlinks.
- Skip noisy or sensitive folders.
- Stop a scan before it becomes too expensive.
- Test scan behavior with small fixtures.

## ðŸ§  Layman Explanation

Searching a server is like checking every shelf in a warehouse. If the warehouse is small, that is easy. If the warehouse has thousands of rooms, blind searching wastes time and may enter places you were not supposed to inspect.

A bounded scan is a search with rules: start here, go this deep, inspect this many items at most, and skip known noisy locations.

> Mental model: a professional scan has brakes, boundaries, and a written reason for every place it enters.

## ðŸŒ Why This Matters

Unbounded filesystem automation can cause real operational problems:

- It can run for too long and block a scheduled job.
- It can traverse large dependency folders or log archives.
- It can follow links into unexpected locations.
- It can collect private names that the report does not need.
- It can make tests slow and unreliable.

DevOps scripts should collect enough evidence to support a decision, not every possible byte on the machine.

## ðŸ“š Concept Walkthrough

| Control | Purpose | Example |
|---|---|---|
| Approved root | Prevents accidental machine-wide scans. | Scan `./server-audit-lab`, not `/`. |
| Max depth | Limits how far below the root to go. | Inspect app folders but not deep caches. |
| Max entries | Limits runtime and report size. | Stop after 500 findings. |
| Skip names | Avoids noisy or sensitive folders. | Skip `.git`, `__pycache__`, `node_modules`. |
| No symlink following | Prevents scope surprises. | Record links instead of entering targets. |

## ðŸ’» Code Example

This example uses `Path.walk()` to scan a small tree with explicit depth and entry limits.

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


SKIP_NAMES = {".git", "__pycache__", "node_modules", ".venv"}


@dataclass(frozen=True)
class ScanEntry:
    relative_path: str
    kind: str
    size_bytes: int


def depth_from(root: Path, directory: Path) -> int:
    relative = directory.relative_to(root)
    if str(relative) == ".":
        return 0
    return len(relative.parts)


def scan_tree(root: Path, max_depth: int, max_entries: int) -> list[ScanEntry]:
    if max_depth < 0:
        raise ValueError("max_depth must be zero or greater")
    if max_entries < 1:
        raise ValueError("max_entries must be at least one")

    resolved_root = root.resolve()
    entries: list[ScanEntry] = []

    for directory, dirnames, filenames in resolved_root.walk(follow_symlinks=False):
        current_depth = depth_from(resolved_root, directory)
        dirnames[:] = [
            name for name in sorted(dirnames)
            if name not in SKIP_NAMES and current_depth < max_depth
        ]

        names = [(name, "directory") for name in dirnames]
        names.extend((name, "file") for name in sorted(filenames))

        for name, kind_hint in names:
            path = directory / name
            try:
                relative = path.relative_to(resolved_root)
                size = path.lstat().st_size
                kind = "symlink" if path.is_symlink() else kind_hint
            except OSError:
                continue
            entries.append(ScanEntry(relative.as_posix(), kind, size))
            if len(entries) >= max_entries:
                return entries

    return entries


class ScanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("server-audit-scan-lab")
        if self.root.exists():
            shutil.rmtree(self.root)
        (self.root / "app" / "logs").mkdir(parents=True)
        (self.root / ".git").mkdir()
        (self.root / "app" / "service.py").write_text("print('ok')\n", encoding="utf-8")
        (self.root / "app" / "logs" / "today.log").write_text("ready\n", encoding="utf-8")
        (self.root / ".git" / "config").write_text("ignored\n", encoding="utf-8")

    def test_scan_skips_configured_names(self) -> None:
        paths = [entry.relative_path for entry in scan_tree(self.root, max_depth=3, max_entries=20)]
        self.assertIn("app", paths)
        self.assertNotIn(".git", paths)
        self.assertNotIn(".git/config", paths)

    def test_scan_respects_depth(self) -> None:
        paths = [entry.relative_path for entry in scan_tree(self.root, max_depth=1, max_entries=20)]
        self.assertIn("app/service.py", paths)
        self.assertNotIn("app/logs/today.log", paths)

    def test_scan_respects_entry_limit(self) -> None:
        entries = scan_tree(self.root, max_depth=3, max_entries=2)
        self.assertEqual(len(entries), 2)
        json.dumps([asdict(entry) for entry in entries])


if __name__ == "__main__":
    unittest.main()
```

## âš ï¸ Common Mistakes

| Mistake | Why It Hurts | Better Choice |
|---|---|---|
| Using `**/*` everywhere | Recursive globbing can be expensive. | Prefer a controlled walk with limits. |
| Following symlinks during audits | Links can leave the approved root. | Record links and review targets separately. |
| Scanning dependency folders | Reports become noisy and slow. | Skip known generated folders. |
| Returning unlimited entries | Reports become unusable. | Enforce a maximum entry count. |

## ðŸ’¡ Reminder

A scan that cannot stop is not production-ready. Always include limits that match the job's purpose.

## ðŸ§¼ Clean-Code Lens

- Put scan policy in named constants or config.
- Validate numeric limits before scanning.
- Keep scan output small and structured.
- Sort names when deterministic reports help testing.
- Treat unreadable paths as reportable conditions in larger tools.

## ðŸ§ª Practice Tasks

1. Add a `skipped_count` summary for skipped directory names.
2. Add a `max_file_size_bytes` filter that records only files under a limit.
3. Write a test proving the scan does not enter a skipped folder.

## âœ… Knowledge Check

1. Why is an unbounded recursive scan risky?
2. What does `max_depth` protect?
3. Why should symlinks be handled carefully?
4. Why is deterministic sorting useful in tests?
5. What folder names are commonly skipped in project scans?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: skip-name branch, counter, summary object
END

TASK 2
BEGIN
  CONSIDER: lstat size, comparison, include or skip
END

TASK 3
BEGIN
  CONSIDER: fixture skipped folder, scan results, assert missing child path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: runtime, scope, symlink target, stable output, generated folders
END
```

## ðŸ”— Resources

- [Python 3.14 pathlib documentation: Path.walk](https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.walk)
- [Python 3.14 os documentation: os.walk](https://docs.python.org/3.14/library/os.html#os.walk)
- [Python 3.14 pathlib documentation: glob patterns](https://docs.python.org/3.14/library/pathlib.html#pattern-language)

## ðŸ§­ Takeaways

- Directory scans need explicit brakes.
- Scope, depth, entry count, skip lists, and symlink rules protect operations work.
- Deterministic scan output makes tests and reviews easier.
- A useful audit collects focused evidence, not everything.
