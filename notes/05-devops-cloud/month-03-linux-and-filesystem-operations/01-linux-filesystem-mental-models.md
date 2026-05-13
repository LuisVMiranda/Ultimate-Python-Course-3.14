# 01 - Linux Filesystem Mental Models

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a Linux filesystem as a tree of locations.
- Distinguish absolute paths, relative paths, home folders, and working directories.
- Describe why DevOps scripts need an explicit audit scope.
- Collect basic runtime path facts with Python.
- Avoid scanning or modifying sensitive system locations by accident.

## ðŸ§  Layman Explanation

A server filesystem is like a building directory. Some rooms contain application code, some contain logs, some contain configuration, and some are restricted utility areas. A good technician does not open every door at random. They first identify the building, the floor, the exact room, and the reason they need to inspect it.

In Python, a path is the written address of a file or folder. The current working directory is where the process is "standing" when it starts. A DevOps script becomes safer when it makes that location visible instead of assuming everyone launched it from the same place.

> Mental model: a server audit starts by asking "Where am I allowed to look?" before it asks "What did I find?"

## ðŸŒ Why This Matters

Many production incidents begin with path confusion. A script writes reports into the wrong directory, reads the wrong configuration file, follows a symlink into an unexpected location, or scans a large system path until the job times out.

Professional DevOps code treats filesystem location as operational evidence:

| Question | Why It Matters | Safe Habit |
|---|---|---|
| What folder did the script start in? | Relative paths depend on it. | Record `Path.cwd()` in reports. |
| What root is approved for scanning? | Audits need boundaries. | Require an explicit root path. |
| Is a path absolute or relative? | Relative paths can mean different things. | Resolve paths before comparing scope. |
| Is this a real server path or a test fixture? | Tests must not inspect the machine. | Use small local fixtures in tests. |

## ðŸ“š Concept Walkthrough

Linux systems usually expose one tree rooted at `/`. Common directories include `/etc` for configuration, `/var` for variable data such as logs, `/opt` for optional application software, and `/home` for user files. Windows uses a different path model, but Python's `pathlib.Path` gives you a consistent way to work with the current platform.

Important vocabulary:

| Term | Plain Meaning | DevOps Meaning |
|---|---|---|
| Root | The top of a tree | `/` on Linux, a drive root such as `C:\` on Windows |
| Current working directory | Where the process is standing | Base for relative paths |
| Home directory | The current user's personal folder | Often useful for user-level tools, not service data |
| Audit scope | Where the script is allowed to inspect | A safety boundary for scans and reports |
| System path | Operating-system owned location | Treat as read-only unless explicitly authorized |

## ðŸ’» Code Example

This example collects path facts without scanning the whole machine.

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import platform
import unittest


@dataclass(frozen=True)
class PathFacts:
    platform_system: str
    current_working_directory: str
    home_directory_available: bool
    requested_root: str
    approved_root: str
    inside_approved_root: bool


def is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def collect_path_facts(requested_root: Path, approved_root: Path) -> PathFacts:
    try:
        home_available = Path.home().exists()
    except RuntimeError:
        home_available = False

    return PathFacts(
        platform_system=platform.system() or "Unknown",
        current_working_directory=str(Path.cwd()),
        home_directory_available=home_available,
        requested_root=str(requested_root),
        approved_root=str(approved_root),
        inside_approved_root=is_inside(requested_root, approved_root),
    )


class PathFactTests(unittest.TestCase):
    def test_inside_scope_is_detected(self) -> None:
        approved = Path("server-audit-lab").resolve()
        requested = approved / "app"
        facts = collect_path_facts(requested, approved)
        self.assertTrue(facts.inside_approved_root)

    def test_outside_scope_is_detected(self) -> None:
        approved = Path("server-audit-lab").resolve()
        requested = approved.parent / "other-project"
        facts = collect_path_facts(requested, approved)
        self.assertFalse(facts.inside_approved_root)

    def test_facts_can_be_serialized(self) -> None:
        facts = collect_path_facts(Path("server-audit-lab"), Path("."))
        payload = json.dumps(asdict(facts), sort_keys=True)
        self.assertIn("current_working_directory", payload)


if __name__ == "__main__":
    unittest.main()
```

## âš ï¸ Common Mistakes

| Mistake | Why It Is Risky | Better Choice |
|---|---|---|
| Scanning `/` by default | It may be huge and sensitive. | Require a specific root. |
| Trusting a relative path blindly | It changes meaning with the launch folder. | Resolve before comparing boundaries. |
| Assuming Linux paths on every machine | Developers may test on Windows or macOS. | Use `Path` and platform facts. |
| Writing findings beside source code automatically | Reports may leak or clutter the project. | Use an explicit output folder. |

## ðŸ’¡ Reminder

Before inspecting files, record the current folder, requested root, approved root, and platform. That evidence explains what the script actually inspected.

## ðŸ§¼ Clean-Code Lens

- Pass paths into functions instead of reading global variables everywhere.
- Separate path validation from report generation.
- Keep the approved root explicit.
- Store path facts as structured data, not informal strings.
- Make tests use small fake folders.

## ðŸ§ª Practice Tasks

1. Write a function that accepts a requested path and returns whether it is inside an approved root.
2. Add a text report line that shows the current working directory and platform.
3. Create a small fixture folder named `server-audit-lab` and test your function with one inside path and one outside path.

## âœ… Knowledge Check

1. What is the difference between an absolute path and a relative path?
2. Why should a server audit script require an explicit root path?
3. What does the current working directory affect?
4. Why should tests use fake folders instead of real system folders?
5. What evidence should a path report include before a scan begins?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Path.resolve, relative_to, ValueError, approved root
END

TASK 2
BEGIN
  CONSIDER: Path.cwd, platform.system, structured report field
END

TASK 3
BEGIN
  CONSIDER: fixture folder, inside child path, sibling outside path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: full location, launch-folder-dependent location, scope control, safe tests, platform and root evidence
END
```

## ðŸ”— Resources

- [Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 os documentation](https://docs.python.org/3.14/library/os.html)
- [Filesystem Hierarchy Standard](https://refspecs.linuxfoundation.org/fhs.shtml)

## ðŸ§­ Takeaways

- Filesystem work starts with location and scope.
- Relative paths depend on the process working directory.
- Server audits should be explicit, bounded, and read-only by default.
- Tests should prove behavior with fake folders, not real system scans.
