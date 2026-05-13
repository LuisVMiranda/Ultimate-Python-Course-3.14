# Modules, Packages, And Init Files

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a module and a package.
- Describe what `__init__.py` does in a regular package.
- Keep package imports quiet by avoiding heavy work at import time.
- Use package-level exports deliberately.
- Demonstrate imports from a controlled local `src/` folder.

## 🧠 Layman Explanation

A module is like one labeled notebook page. A package is like a labeled binder that can contain many pages and smaller binders. The `__init__.py` file is the binder's front page: it marks the folder as a regular package and can choose what names are easy to reach from the outside.

> Key mental model: importing a package should make useful names available, not secretly run the application.

## 🌍 Why This Matters

Packaging depends on import behavior. If importing your package prints messages, reads private files, starts network calls, or changes global state, tests and users will have a bad time. Professional packages keep import-time behavior small and predictable.

| Term | Plain Meaning | Packaging Relevance |
|---|---|---|
| Module | One `.py` file | Holds focused logic |
| Package | Importable folder | Groups related modules |
| `__init__.py` | Package startup file | Exposes selected public names |
| Import side effect | Work that happens during import | Should be minimal and intentional |
| Namespace | Place where names live | Prevents name collisions |

## 📚 Concept Walkthrough

Python's documentation describes modules as files that contain Python definitions and statements. Regular packages are commonly represented by directories containing an `__init__.py` file. This lesson uses regular packages because they are the clearest starting point for beginners.

Keep `__init__.py` boring at first:

```text
src/report_tools/
  __init__.py
  totals.py
```

The implementation can live in `totals.py`, while `__init__.py` imports only the names that users should reach easily.

## 💻 Code Example: Importing A Small Regular Package

The example writes a tiny package under `generated/`, temporarily adds its `src/` folder to `sys.path`, imports it, and restores `sys.path`. In real packaged projects, editable installation is the normal development route; this controlled path change is only for a single-file classroom demo.

```python
from __future__ import annotations

import importlib
import sys
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import Iterator


sys.dont_write_bytecode = True
PROJECT_ROOT = Path("generated/month02-package-layout/report-tools-demo")
SRC_DIR = PROJECT_ROOT / "src"
PACKAGE_DIR = SRC_DIR / "report_tools"


@contextmanager
def temporary_import_path(path: Path) -> Iterator[None]:
    resolved = str(path.resolve())
    original = list(sys.path)
    try:
        sys.path.insert(0, resolved)
        importlib.invalidate_caches()
        yield
    finally:
        sys.path[:] = original
        importlib.invalidate_caches()


def write_package() -> None:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    (PACKAGE_DIR / "totals.py").write_text(
        '''"""Calculation helpers for fictional reports."""

def total_minutes(minutes: list[int]) -> int:
    if any(value < 0 for value in minutes):
        raise ValueError("minutes cannot be negative")
    return sum(minutes)
''',
        encoding="utf-8",
    )
    (PACKAGE_DIR / "__init__.py").write_text(
        '''"""Public API for report_tools."""

from .totals import total_minutes

__all__ = ["total_minutes"]
''',
        encoding="utf-8",
    )


def import_report_tools() -> ModuleType:
    with temporary_import_path(SRC_DIR):
        return importlib.import_module("report_tools")


def main() -> None:
    write_package()
    package = import_report_tools()
    print(package.total_minutes([30, 45, 15]))
    print(package.__all__)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Putting application startup code inside `__init__.py`.
- Importing every internal helper at package level before there is a reason.
- Letting imports read private user files or environment secrets.
- Forgetting that import side effects run during tests too.
- Confusing a folder with a package before checking import behavior.

## 💡 Reminder

The best beginner `__init__.py` is small: a docstring, a few deliberate exports, and no surprise work.

## 🧼 Clean-Code Lens

- Keep package initialization lightweight.
- Put real behavior in focused modules.
- Export only names that users should treat as stable.
- Keep validation inside functions, not import-time scripts.
- Restore temporary import-path changes in demos and tests.

## 🧪 Practice Tasks

1. Add a `average_minutes()` function to `totals.py`.
2. Export the new function from `__init__.py`.
3. Add a validation rule that rejects an empty list.
4. Explain why printing from `__init__.py` would be a bad habit.
5. Change the package name and predict what import statement must change.

## ✅ Knowledge Check

1. What is a Python module?
2. What makes a regular package different from a plain folder?
3. Why should `__init__.py` avoid heavy work?
4. What does `__all__` communicate in this example?
5. Why does the demo restore `sys.path` after importing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: .py file, __init__.py, quiet loading, public names, temporary path cleanup
  WATCH: package loading should not start the application
END

PRACTICE
BEGIN
  ADD: average helper, package export, empty input validation, side-effect explanation, renamed package access
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python 3.14 documentation: Packages in the import system](https://docs.python.org/3.14/reference/import.html#packages)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- A module is a file; a regular package is commonly a directory with `__init__.py`.
- `__init__.py` should define package identity and selected exports, not run hidden work.
- Import side effects become testing and packaging problems.
- Temporary import-path demos must restore global state.
- Clear package boundaries make later metadata and installs easier.
