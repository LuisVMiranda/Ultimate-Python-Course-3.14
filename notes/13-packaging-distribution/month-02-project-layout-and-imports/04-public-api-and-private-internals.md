# Public API And Private Internals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a package public API means.
- Use leading underscores to signal internal helpers.
- Use `__all__` as a simple public-name list.
- Keep user-facing functions small and stable.
- Review exported names before packaging.

## 🧠 Layman Explanation

A package API is like a restaurant menu. The menu lists what customers should order. The kitchen has many tools and prep steps, but customers do not need to know every internal detail. In Python, public names are the menu; private helpers are kitchen tools.

> Key mental model: public names are promises; internal helpers are implementation details.

## 🌍 Why This Matters

Once people import your package, they may build their own code around the names you expose. If every helper looks public, users may depend on functions you wanted to change later. Packaging work becomes easier when the project has a small, intentional public surface.

| Name Type | Example | Meaning |
|---|---|---|
| Public function | `clean_title()` | Intended for users |
| Internal helper | `_collapse_spaces()` | Implementation detail |
| Public list | `__all__` | Names exported intentionally |
| Module name | `formatting.py` | Focused implementation area |
| Package import | `from text_cleaner import clean_title` | User-facing access pattern |

## 📚 Concept Walkthrough

Python does not enforce privacy like some languages do. A leading underscore is a convention that means "internal; use at your own risk." A package can also define `__all__` to document which names should be treated as exported.

For beginner packages, keep the public API tiny:

```text
src/text_cleaner/
  __init__.py       exports clean_title
  formatting.py     contains clean_title and _collapse_spaces
```

This shape gives users one obvious import while leaving room to refactor internals later.

## 💻 Code Example: Reviewing A Public API

The example creates a package, imports it from a controlled local `src/` path, and checks that only intended public names are exported.

```python
from __future__ import annotations

import importlib
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


sys.dont_write_bytecode = True
PROJECT_ROOT = Path("generated/month02-package-layout/public-api-demo")
SRC_DIR = PROJECT_ROOT / "src"
PACKAGE_DIR = SRC_DIR / "text_cleaner"


@contextmanager
def temporary_import_path(path: Path) -> Iterator[None]:
    original = list(sys.path)
    try:
        sys.path.insert(0, str(path.resolve()))
        importlib.invalidate_caches()
        yield
    finally:
        sys.path[:] = original
        importlib.invalidate_caches()


def write_package() -> None:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    (PACKAGE_DIR / "formatting.py").write_text(
        '''"""Formatting helpers."""

def _collapse_spaces(text: str) -> str:
    return " ".join(text.split())

def clean_title(text: str) -> str:
    cleaned = _collapse_spaces(text.strip())
    if not cleaned:
        raise ValueError("title cannot be blank")
    return cleaned.title()
''',
        encoding="utf-8",
    )
    (PACKAGE_DIR / "__init__.py").write_text(
        '''"""Public API for text_cleaner."""

from .formatting import clean_title

__all__ = ["clean_title"]
''',
        encoding="utf-8",
    )


def load_package_exports() -> tuple[str, ...]:
    with temporary_import_path(SRC_DIR):
        package = importlib.import_module("text_cleaner")
        return tuple(package.__all__)


def find_suspicious_exports(exports: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(name for name in exports if name.startswith("_"))


def main() -> None:
    write_package()
    exports = load_package_exports()
    suspicious = find_suspicious_exports(exports)
    print(f"exports={exports}")
    print(f"suspicious={suspicious}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Exporting every function because it feels convenient.
- Naming internal helpers without underscores and then changing them often.
- Treating `__all__` as security. It is documentation and import behavior, not access control.
- Letting public functions return inconsistent types.
- Forgetting to test user-facing imports.

## 💡 Reminder

Public API design is a packaging decision. Every public name should earn its place.

## 🧼 Clean-Code Lens

- Keep public functions stable and well named.
- Hide messy details behind internal helpers.
- Validate inputs at the public boundary.
- Keep `__init__.py` exports small.
- Test the import pattern users are expected to write.

## 🧪 Practice Tasks

1. Add a public `clean_sentence()` function and export it intentionally.
2. Add an internal `_reject_control_characters()` helper.
3. Update the suspicious-export check to reject duplicate names.
4. Explain why `__all__` is not a security feature.
5. Write a test idea for the public `clean_title()` behavior.

## ✅ Knowledge Check

1. What does "public API" mean for a package?
2. What does a leading underscore usually signal in Python?
3. Why should a beginner package keep `__all__` small?
4. Where should input validation usually happen?
5. Why should tests import the package the way users will?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: stable user-facing names, internal convention, small export surface, public boundary, realistic package access
  WATCH: __all__ documents intent but does not secure internals
END

PRACTICE
BEGIN
  ADD: public function, private helper, duplicate check, security explanation, user-facing access test case
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Importing from packages](https://docs.python.org/3.14/tutorial/modules.html#importing-from-a-package)
- [Official Python 3.14 documentation: The import system](https://docs.python.org/3.14/reference/import.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Public package names are promises to users.
- Internal helpers should be easy to identify.
- `__all__` helps document exported names.
- Small public APIs are easier to test, document, and preserve.
- Packaging starts with clear boundaries before build files appear.
