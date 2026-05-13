# Build Smoke Checks and Release Folders

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a build artifact is.
- Create a clean release staging folder.
- Use smoke checks to catch missing files before a handoff.
- Avoid copying private or generated development files into releases.

## 🧠 Layman Explanation

A release folder is a clean table where you place only the files that belong in the handoff. A smoke check is a quick look for smoke before you declare the tool usable. It does not prove everything, but it catches obvious danger early.

> Key mental model: a release folder should be intentionally assembled, not swept up from your whole workspace.

## 🌍 Why This Matters

In real teams, release mistakes are often boring: missing README files, stale versions, copied `.venv` folders, private logs, broken entry points, or a package that imports only from the developer's machine. A desktop app can look polished and still fail on another computer.

| Check | What It Catches |
|---|---|
| Required file check | Missing metadata, README, or package modules |
| Forbidden folder check | `.venv`, `__pycache__`, generated test output |
| Import smoke check | Broken package imports |
| Metadata smoke check | Missing version or entry point |
| Resource smoke check | Missing templates/icons/help files |

## 📚 Concept Walkthrough

Python packaging tools often create `dist/` artifacts such as wheels and source distributions. Some desktop workflows later freeze an app into platform-specific executables, but a clean package-shaped project should come first.

Python 3.14 also adds useful `pathlib` copy helpers, including `Path.copy()` and `Path.copy_into()`. They can make release staging clearer, but they still need a careful allowlist. Do not recursively copy your entire project just because the API makes copying convenient.

| Artifact | Meaning | Beginner-Level Use |
|---|---|---|
| Source tree | Editable project files | Development and tests |
| Staging folder | Clean assembled handoff | Manual review and smoke checks |
| Wheel | Built installable package | Install into an environment |
| Zipapp | Executable Python zip archive | Simple apps with suitable dependencies |
| Frozen executable | Platform-specific bundle | Later tool-specific distribution |

## 💻 Code Example

This example creates a release staging folder from an allowlist. It copies only public project files and package code.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tempfile


ALLOWED_RELEASE_ITEMS = ("README.md", "pyproject.toml", "src")
FORBIDDEN_NAMES = {".venv", "__pycache__", ".git", ".generated-data", "private-notes.txt"}


@dataclass(frozen=True)
class ReleaseReport:
    staged_files: tuple[str, ...]
    blocked_items: tuple[str, ...]

    def passed(self) -> bool:
        return not self.blocked_items and bool(self.staged_files)


def create_sample_project(root: Path) -> None:
    package = root / "src" / "deskcheck"
    package.mkdir(parents=True)
    (root / "README.md").write_text("# DeskCheck\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='deskcheck'\nversion='0.1.0'\n", encoding="utf-8")
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "app.py").write_text("def main():\n    return 0\n", encoding="utf-8")
    (root / ".venv").mkdir()
    (root / "private-notes.txt").write_text("do not ship\n", encoding="utf-8")


def stage_release(project_root: Path, release_root: Path) -> ReleaseReport:
    release_root.mkdir(parents=True, exist_ok=True)
    blocked = tuple(
        item.name for item in project_root.iterdir() if item.name in FORBIDDEN_NAMES
    )

    staged: list[str] = []
    for name in ALLOWED_RELEASE_ITEMS:
        source = project_root / name
        if not source.exists():
            continue
        target = release_root / name
        source.copy(target)
        staged.append(name)

    return ReleaseReport(staged_files=tuple(staged), blocked_items=blocked)


def list_release_files(root: Path) -> list[str]:
    return sorted(str(path.relative_to(root)).replace("\\", "/") for path in root.rglob("*") if path.is_file())


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        workspace = Path(temporary)
        project = workspace / "deskcheck"
        release = workspace / "release" / "deskcheck-0.1.0"
        project.mkdir()
        create_sample_project(project)

        report = stage_release(project, release)
        print(f"Blocked source items: {report.blocked_items}")
        print(f"Staged top-level items: {report.staged_files}")
        print("Release files:")
        for file_name in list_release_files(release):
            print(f"- {file_name}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Copying the whole project directory into a release.
- Shipping `.venv`, `__pycache__`, test databases, or private logs.
- Calling a smoke check "full QA."
- Building from a dirty folder without knowing what changed.
- Forgetting that wheels, zipapps, and frozen apps have different limitations.

## 💡 Reminder

Release staging should use an allowlist. You choose what goes in.

## 🧼 Clean-Code Lens

- Keep release scripts deterministic.
- Prefer explicit file lists over broad recursive copying.
- Fail loudly when required files are missing.
- Store generated artifacts under clear generated or `dist/` folders.
- Keep credentials, private data, and local logs outside all release paths.

## 🧪 Practice Tasks

1. Add `LICENSE` to the allowed release items and fail if it is missing.
2. Extend `FORBIDDEN_NAMES` with a fake local database name.
3. Add a smoke check that verifies `src/deskcheck/app.py` exists in the release folder.
4. Explain when a zipapp is useful and when it is the wrong tool.

## ✅ Knowledge Check

1. What is a build artifact?
2. Why should release staging use an allowlist?
3. What does a smoke check prove?
4. Why should `.venv` stay out of a release folder?
5. What Python 3.14 `pathlib` helper did the example use?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: LICENSE to allowed list
  CHECK: exists before staging
END

TASK 2
BEGIN
  ADD: local.sqlite3 or *.db policy
  REPORT: blocked item
END

TASK 3
BEGIN
  ASSERT: release / src / deskcheck / app.py exists
END

TASK 4
BEGIN
  USEFUL: simple pure-Python executable archive
  WRONG: native extensions, complex platform installers
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: generated output, explicit copy, shallow proof, non-portable environment, Path.copy
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib copying and moving](https://docs.python.org/3.14/library/pathlib.html#copying-moving-and-deleting)
- [Official Python 3.14 documentation: zipapp](https://docs.python.org/3.14/library/zipapp.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/)

## 🧭 Takeaways

- Release folders should be assembled intentionally.
- Smoke checks catch obvious packaging failures early.
- `Path.copy()` is useful, but policy matters more than convenience.
- Standard package checks should happen before platform-specific freezing.
