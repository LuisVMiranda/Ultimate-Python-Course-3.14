# Packaging Mental Models and Project Shape

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain packaging as a handoff problem, not just a command.
- Identify which desktop-app parts belong in importable modules.
- Separate GUI startup from business logic.
- Audit a small project shape before trying to distribute it.

## 🧠 Layman Explanation

Packaging a desktop app is like preparing a tool for another worker. The tool needs a clear name, all required parts, instructions for starting it, and no private scraps from your own desk mixed into the box.

For Python, the "box" usually starts as a package: importable code, metadata, resources, tests, and launch commands. A desktop installer or executable can come later, but it should not be the first time you discover that your app only works on your machine.

> Key mental model: packaging rewards boring project structure and punishes hidden assumptions.

## 🌍 Why This Matters

Real teams package internal desktop utilities for support desks, labs, finance operations, field teams, schools, factories, and clinics. The app may be simple, but the handoff still needs professional discipline:

- another person should know how to install it;
- startup should not depend on your current working directory;
- tests should run without opening windows;
- private files should not be bundled accidentally;
- metadata should say which Python versions are supported.

| Packaging Concern | Beginner Mistake | Professional Habit |
|---|---|---|
| Startup | Run code at import time | Use a `main()` function |
| GUI | Open Tkinter during tests | Gate GUI with `--show` or a GUI entry point |
| Resources | Read `./logo.png` from the current folder | Read resources from package or explicit paths |
| User data | Save next to source files | Use an explicit app-data location |
| Handoff | Send a loose script | Ship a package with metadata and smoke checks |

## 📚 Concept Walkthrough

Before packaging, ask whether your app has a clean shape.

| Layer | What It Owns | Packaging Benefit |
|---|---|---|
| Package module | Importable Python code | Can be tested and installed |
| App core | Validation, commands, formatting | Works without a display |
| GUI shell | Tkinter widgets and event bindings | Can launch only when requested |
| Metadata | Name, version, Python support | Install tools know what the project is |
| Smoke checks | Startup and configuration checks | Catches broken packages early |

The first packaging skill is not memorizing a build command. It is recognizing when the code is too tangled to package safely.

## 💻 Code Example

This example audits a tiny project shape. It does not build a wheel. It checks for habits that make later packaging easier.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tempfile


REQUIRED_FILES = (
    "pyproject.toml",
    "README.md",
    "src/desktool/__init__.py",
    "src/desktool/app.py",
    "tests/test_smoke.py",
)


@dataclass(frozen=True)
class PackagingAudit:
    root: Path
    missing_files: tuple[str, ...]
    has_src_layout: bool
    opens_gui_at_import_risk: bool

    def is_ready_for_first_package(self) -> bool:
        return (
            not self.missing_files
            and self.has_src_layout
            and not self.opens_gui_at_import_risk
        )


def contains_top_level_mainloop(source: str) -> bool:
    lines = source.splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if "mainloop()" in stripped and not line.startswith((" ", "\t")):
            return True
    return False


def audit_project(root: Path) -> PackagingAudit:
    missing = tuple(
        relative for relative in REQUIRED_FILES if not (root / relative).exists()
    )
    app_file = root / "src" / "desktool" / "app.py"
    source = app_file.read_text(encoding="utf-8") if app_file.exists() else ""
    return PackagingAudit(
        root=root,
        missing_files=missing,
        has_src_layout=(root / "src" / "desktool").is_dir(),
        opens_gui_at_import_risk=contains_top_level_mainloop(source),
    )


def create_demo_project(root: Path) -> None:
    package_dir = root / "src" / "desktool"
    tests_dir = root / "tests"
    package_dir.mkdir(parents=True)
    tests_dir.mkdir()
    (root / "pyproject.toml").write_text(
        "[project]\nname = 'desktool'\nversion = '0.1.0'\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("# DeskTool\n", encoding="utf-8")
    (package_dir / "__init__.py").write_text("", encoding="utf-8")
    (package_dir / "app.py").write_text(
        "def main() -> int:\n    return 0\n",
        encoding="utf-8",
    )
    (tests_dir / "test_smoke.py").write_text(
        "def test_imports():\n    import desktool\n",
        encoding="utf-8",
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary) / "desktool-project"
        root.mkdir()
        create_demo_project(root)
        audit = audit_project(root)
        print(f"Missing files: {audit.missing_files}")
        print(f"src layout: {audit.has_src_layout}")
        print(f"GUI import risk: {audit.opens_gui_at_import_risk}")
        print(f"Ready for first package: {audit.is_ready_for_first_package()}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating packaging as a way to hide messy code.
- Opening a Tkinter window as soon as a module is imported.
- Saving user data beside source files because it worked during development.
- Copying personal test files, screenshots, `.venv`, or database files into a release folder.
- Assuming a Windows shortcut, a wheel, a zipapp, and a frozen executable solve the same problem.

## 💡 Reminder

Package-ready desktop code starts with importable modules and explicit startup, not with a build command.

## 🧼 Clean-Code Lens

- Put app decisions in normal functions and classes.
- Keep `main()` small and boring.
- Keep GUI construction inside a function such as `show_gui()`.
- Make tests call the core without requiring a display.
- Avoid reading from the current working directory unless the path is an explicit user choice.

## 🧪 Practice Tasks

1. Draw the layers of a previous Tkinter app: core, GUI shell, resources, metadata, tests.
2. Find one place where a project depends on the current working directory and propose a safer path.
3. Write a short packaging-readiness checklist for a fictional inventory viewer.
4. Explain why a top-level `root.mainloop()` makes automated tests fragile.

## ✅ Knowledge Check

1. Why is packaging best understood as a handoff problem?
2. What is the benefit of a `src/` layout for a package?
3. Why should Tkinter startup happen inside a function?
4. What kinds of files should not be copied into release artifacts?
5. What does a smoke check prove, and what does it not prove?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  MAP: validation, state, UI, files, tests
  MARK: what can run headlessly
END

TASK 2
BEGIN
  FIND: relative open/read/write
  REPLACE: explicit Path from user, package resource, or app-data folder
END

TASK 3
BEGIN
  INCLUDE: metadata, Python version, entry point, tests, resource policy
END

TASK 4
BEGIN
  EXPLAIN: module-load side effect, display requirement, hard-to-test startup
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: handoff, loadable package, explicit startup, private files, shallow startup proof
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

## 🧭 Takeaways

- Packaging starts with structure.
- GUI startup should be explicit.
- A package should contain project code and resources, not private local state.
- Headless smoke checks protect desktop apps from broken handoffs.
