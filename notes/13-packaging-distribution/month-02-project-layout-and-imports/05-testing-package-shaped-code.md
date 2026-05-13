# Testing Package-Shaped Code

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why tests should target package behavior, not file accidents.
- Build deterministic checks for a small `src/` package.
- Test public imports and input validation.
- Avoid tests that depend on live installs, private paths, or network access.
- Connect layout testing to future packaging confidence.

## 🧠 Layman Explanation

Testing package-shaped code is like checking the front door instead of crawling through a window. Users will import the package through its public entrance. Your tests should use that same entrance whenever possible.

> Key mental model: package tests should prove the public import path and behavior work together.

## 🌍 Why This Matters

A function can pass when run from a loose script but fail after the project becomes installable. Package-shaped tests catch import mistakes, missing `__init__.py` exports, and accidental reliance on the current working directory.

| Test Target | What It Proves | Bad Alternative |
|---|---|---|
| Public import | Users can reach the API | Importing private files by path only |
| Validation behavior | Bad input fails clearly | Letting errors appear deep inside helpers |
| Deterministic output | Results are stable | Depending on current time or network |
| Layout existence | Source and tests are present | Assuming folders were created |
| No private paths | Project is shareable | Hard-coding local user folders |

## 📚 Concept Walkthrough

Month 02 uses `unittest` because it is part of the Python standard library. The tests are intentionally small:

- Does the package import through `src/`?
- Does the public function handle normal input?
- Does the public function reject invalid input?
- Does the package expose the expected public names?

Later months will test installed packages more realistically. For now, the point is to test behavior through the package boundary.

## 💻 Code Example: Standard-Library Package Tests

The example writes a small package and runs tests against the public import.

```python
from __future__ import annotations

import importlib
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


sys.dont_write_bytecode = True
PROJECT_ROOT = Path("generated/month02-package-layout/package-tests-demo")
SRC_DIR = PROJECT_ROOT / "src"
PACKAGE_DIR = SRC_DIR / "text_metrics"


@contextmanager
def temporary_import_path(path: Path) -> Iterator[None]:
    original = list(sys.path)
    try:
        sys.path.insert(0, str(path.resolve()))
        importlib.invalidate_caches()
        yield
    finally:
        sys.path[:] = original
        sys.modules.pop("text_metrics", None)
        importlib.invalidate_caches()


def write_package() -> None:
    PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    (PACKAGE_DIR / "counts.py").write_text(
        '''"""Text-counting helpers."""

def count_words(text: str) -> int:
    words = text.split()
    if not words:
        raise ValueError("text must contain at least one word")
    return len(words)
''',
        encoding="utf-8",
    )
    (PACKAGE_DIR / "__init__.py").write_text(
        '''"""Public API for text_metrics."""

from .counts import count_words

__all__ = ["count_words"]
''',
        encoding="utf-8",
    )


class PackageShapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        write_package()

    def test_public_import_exposes_count_words(self) -> None:
        with temporary_import_path(SRC_DIR):
            package = importlib.import_module("text_metrics")
            self.assertEqual(package.__all__, ["count_words"])

    def test_count_words_counts_visible_words(self) -> None:
        with temporary_import_path(SRC_DIR):
            package = importlib.import_module("text_metrics")
            self.assertEqual(package.count_words("clean package layout"), 3)

    def test_count_words_rejects_blank_text(self) -> None:
        with temporary_import_path(SRC_DIR):
            package = importlib.import_module("text_metrics")
            with self.assertRaises(ValueError):
                package.count_words("   ")

    def test_project_keeps_tests_outside_src_package(self) -> None:
        tests_dir = PROJECT_ROOT / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        self.assertFalse((PACKAGE_DIR / "tests").exists())
        self.assertTrue(tests_dir.exists())


def main() -> None:
    program = unittest.main(argv=["package-shape-tests"], exit=False)
    if not program.result.wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Testing only the helper file and never testing the package import.
- Writing tests that pass because the current directory is convenient.
- Leaving generated test artifacts inside `src/`.
- Testing private helpers more than public behavior.
- Relying on third-party test tools before understanding basic test boundaries.

## 💡 Reminder

Before packaging gets advanced, prove that the public package import and core behavior work.

## 🧼 Clean-Code Lens

- Keep tests deterministic and local-only.
- Test invalid input at the public function boundary.
- Keep test files outside the import package.
- Avoid network calls, live package installs, and private user paths.
- Clean temporary import state when a demo changes `sys.path`.

## 🧪 Practice Tasks

1. Add a `count_characters()` public function and test it.
2. Add a test that checks `__all__` has no private names.
3. Add a layout check that rejects `tests/` inside the package directory.
4. Explain how these tests would change after an editable install.
5. Write a test name that clearly describes blank input behavior.

## ✅ Knowledge Check

1. Why should package tests import the public package?
2. What does the blank-text test prove?
3. Why are tests kept outside `src/text_metrics/`?
4. Why does the demo remove `text_metrics` from `sys.modules`?
5. What makes these tests deterministic?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: user-facing package access, validation boundary, tests outside package, module cache cleanup, no live dependencies
  WATCH: tests should describe behavior rather than implementation accidents
END

PRACTICE
BEGIN
  ADD: character function, __all__ check, package tests rejection, editable-install note, descriptive test name
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python 3.14 documentation: The import system](https://docs.python.org/3.14/reference/import.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Package-shaped tests should exercise package-shaped imports.
- Public behavior matters more than private helper details.
- Deterministic tests avoid network, clock, and machine-specific assumptions.
- Import caches can affect repeated tests and demos.
- Good Month 02 tests make later packaging work less fragile.
