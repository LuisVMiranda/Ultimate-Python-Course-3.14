# Project Layout Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain project layout in everyday language.
- Identify the purpose of `src/`, `tests/`, `README.md`, and future packaging files.
- Validate a small project layout before writing packaging metadata.
- Avoid mixing importable code, generated files, and private local machine paths.
- Describe how layout choices affect future distribution.

## 🧠 Layman Explanation

A Python project is like a workshop. The root folder is the front desk, `src/` is where the reusable product is built, `tests/` is where quality checks live, and `generated/` is where disposable outputs can go. If every tool is thrown onto the same table, the project may still work today, but it becomes hard to package, test, and explain.

> Key mental model: a good layout tells Python, developers, and future packaging tools where each kind of work belongs.

## 🌍 Why This Matters

In real teams, packaging trouble often starts before `pyproject.toml` exists. A project with unclear layout can accidentally import a local file instead of the package that would be installed later. It can also leak temporary outputs, private paths, or test-only helpers into code meant for users.

| Folder Or File | Job | Professional Habit |
|---|---|---|
| `README.md` | Explains the project | Keep setup and usage visible |
| `src/package_name/` | Holds importable package code | Keep reusable code separate from project admin files |
| `tests/` | Holds checks | Test behavior from the outside |
| `generated/` | Holds disposable outputs | Keep runtime artifacts out of the package |
| `pyproject.toml` | Later packaging metadata | Add after layout intent is clear |

## 📚 Concept Walkthrough

Month 02 is not publishing yet. The goal is to shape code so it could become publishable later. A beginner-friendly layout for a small package-shaped utility can start like this:

```text
text-cleaner-project/
  README.md
  src/
    text_cleaner/
      __init__.py
      cleanup.py
  tests/
    test_cleanup.py
```

The package name uses an underscore because Python imports use identifiers such as `text_cleaner`. The future distribution name may use a hyphen, such as `text-cleaner`, but that distinction will be handled later.

## 💻 Code Example: Layout Validator

This example creates a small local scaffold and checks that the important folders are in the expected places. It writes only under `generated/month02-package-layout/`.

```python
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


GENERATED_ROOT = Path("generated/month02-package-layout")
EXPECTED_PATHS = (
    "README.md",
    "src/text_cleaner/__init__.py",
    "src/text_cleaner/cleanup.py",
    "tests/test_cleanup.py",
)


@dataclass(frozen=True)
class LayoutCheck:
    project_name: str
    expected_count: int
    missing: tuple[str, ...]
    unexpected_python_at_root: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.missing and not self.unexpected_python_at_root


def safe_project_dir(project_name: str) -> Path:
    if not project_name.replace("_", "").isalnum() or project_name.startswith("."):
        raise ValueError("project_name must use letters, numbers, or underscores")
    root = GENERATED_ROOT.resolve()
    project_dir = (GENERATED_ROOT / project_name).resolve()
    if project_dir != root and root not in project_dir.parents:
        raise ValueError("project directory must stay under generated/month02-package-layout")
    return project_dir


def create_minimal_layout(project_name: str) -> Path:
    project_dir = safe_project_dir(project_name)
    for relative_path in EXPECTED_PATHS:
        file_path = project_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if relative_path.endswith(".py"):
            file_path.write_text('"""Small package-layout demo file."""\n', encoding="utf-8")
        else:
            file_path.write_text("# Text Cleaner\n\nPackage-shaped demo project.\n", encoding="utf-8")
    return project_dir


def inspect_layout(project_dir: Path) -> LayoutCheck:
    missing = tuple(path for path in EXPECTED_PATHS if not (project_dir / path).exists())
    root_python_files = tuple(sorted(path.name for path in project_dir.glob("*.py")))
    return LayoutCheck(
        project_name=project_dir.name,
        expected_count=len(EXPECTED_PATHS),
        missing=missing,
        unexpected_python_at_root=root_python_files,
    )


def main() -> None:
    project_dir = create_minimal_layout("text_cleaner_project")
    result = inspect_layout(project_dir)
    print(json.dumps(asdict(result) | {"passed": result.passed}, indent=2))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Putting every `.py` file at the project root.
- Naming the project folder with spaces, punctuation, or a private customer name.
- Treating `generated/` outputs as package source code.
- Forgetting `tests/` until after the project is already hard to change.
- Assuming a folder is package-ready just because a script runs from the current directory.

## 💡 Reminder

Layout is a communication tool. It tells future readers what is reusable code, what is test code, and what is disposable output.

## 🧼 Clean-Code Lens

- Keep importable code under one clear package directory.
- Keep generated files outside `src/`.
- Keep tests separate from the package implementation.
- Use safe, boring names that work across Windows, macOS, and Linux.
- Validate path boundaries before writing generated scaffolds.

## 🧪 Practice Tasks

1. Add a `docs/` folder to the expected layout and explain what belongs there.
2. Modify the validator to reject project names longer than 40 characters.
3. Add a check that warns when `generated/` appears under `src/`.
4. Write a short explanation of why `README.md` is not package logic.
5. Compare this layout with a one-file script and list two tradeoffs.

## ✅ Knowledge Check

1. What is the main job of `src/` in this lesson?
2. Why should generated output not live inside the package source folder?
3. What problem can root-level `.py` files create as a project grows?
4. Why does the example validate the output directory?
5. How does `tests/` help future packaging work?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: reusable code, disposable output boundary, accidental imports, generated path safety, outside-behavior checks
  WATCH: layout is about future packaging readiness, not publishing yet
END

PRACTICE
BEGIN
  CONSIDER: docs purpose, name rule, generated folder warning, README audience, script-to-package tradeoff
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python 3.14 documentation: The import system](https://docs.python.org/3.14/reference/import.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

## 🧭 Takeaways

- Project layout is the bridge from scripts to packages.
- `src/` helps separate reusable importable code from project admin files.
- `tests/` should appear early, not after packaging becomes painful.
- Generated artifacts should stay outside package source.
- Month 02 prepares the shape that later metadata, builds, and releases will use.
