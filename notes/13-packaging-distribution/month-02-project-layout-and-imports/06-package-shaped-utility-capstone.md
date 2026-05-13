# Package-Shaped Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a small package-shaped utility under `src/`.
- Separate public functions from internal helpers.
- Generate a safe local scaffold without installing or publishing anything.
- Validate package layout, public imports, and text-cleaning behavior.
- Produce a reviewable layout report for future packaging work.

## 🧠 Layman Explanation

This capstone turns the workshop into a small, labeled product shelf. You will create the folders, package files, tests, and report that a future packaging month can build on. You are not publishing the package yet; you are making it easy to package later.

> Key mental model: a package-shaped utility is code arranged as if other people will import it.

## 🌍 Why This Matters

Employers and collaborators care about whether a project is understandable after they clone it. A package-shaped utility shows that you can organize code, control public names, test behavior, and avoid machine-specific assumptions before reaching for publishing tools.

| Capstone Piece | What It Demonstrates | Safety Boundary |
|---|---|---|
| `src/text_cleaner/` | Importable package shape | No hidden startup work |
| `__init__.py` | Public API | Exports only intended names |
| `cleanup.py` | Focused implementation | Validation inside functions |
| `tests/` | Behavior checks | Standard library only |
| `layout-report.json` | Review evidence | Generated locally under `generated/` |

## 📚 Concept Walkthrough

The final structure will look like this:

```text
generated/month02-package-layout/text-cleaner-capstone/
  README.md
  layout-report.json
  src/
    text_cleaner/
      __init__.py
      cleanup.py
  tests/
    test_cleanup.py
```

The package can be imported as `text_cleaner` when the `src/` directory is on the import path. Later months will replace the teaching-only path step with proper packaging metadata and install workflows.

## 💻 Code Example: Complete Capstone

Save this as `package_layout_capstone.py`. Run the demo with `python package_layout_capstone.py`. Run tests with `python package_layout_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import importlib
import json
import sys
import unittest
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterator


sys.dont_write_bytecode = True
GENERATED_ROOT = Path("generated/month02-package-layout")
PROJECT_SLUG = "text-cleaner-capstone"
PACKAGE_NAME = "text_cleaner"


@dataclass(frozen=True)
class LayoutReport:
    project_slug: str
    package_name: str
    files_created: tuple[str, ...]
    public_exports: tuple[str, ...]
    checks: tuple[str, ...]


@contextmanager
def temporary_import_path(path: Path) -> Iterator[None]:
    original = list(sys.path)
    try:
        sys.path.insert(0, str(path.resolve()))
        importlib.invalidate_caches()
        yield
    finally:
        sys.path[:] = original
        sys.modules.pop(PACKAGE_NAME, None)
        sys.modules.pop(f"{PACKAGE_NAME}.cleanup", None)
        importlib.invalidate_caches()


def safe_project_dir(project_slug: str = PROJECT_SLUG) -> Path:
    if "/" in project_slug or "\\" in project_slug or project_slug.startswith("."):
        raise ValueError("project_slug must be a simple folder name")
    root = GENERATED_ROOT.resolve()
    project_dir = (GENERATED_ROOT / project_slug).resolve()
    if project_dir != root and root not in project_dir.parents:
        raise ValueError("project directory must stay under generated/month02-package-layout")
    return project_dir


def package_files(project_dir: Path) -> dict[str, str]:
    return {
        "README.md": """# Text Cleaner Capstone

Small package-shaped utility for cleaning fictional support-ticket titles.
""",
        f"src/{PACKAGE_NAME}/__init__.py": '''"""Public API for text_cleaner."""

from .cleanup import clean_title, clean_words

__all__ = ["clean_title", "clean_words"]
''',
        f"src/{PACKAGE_NAME}/cleanup.py": '''"""Text cleanup helpers."""

def _collapse_spaces(text: str) -> str:
    return " ".join(text.split())

def clean_title(text: str) -> str:
    cleaned = _collapse_spaces(text.strip())
    if not cleaned:
        raise ValueError("title cannot be blank")
    return cleaned.title()

def clean_words(text: str) -> list[str]:
    cleaned = _collapse_spaces(text.strip().lower())
    if not cleaned:
        raise ValueError("text must contain at least one word")
    return cleaned.split()
''',
        "tests/test_cleanup.py": '''"""Tests for the text_cleaner public API."""

import unittest

from text_cleaner import clean_title, clean_words


class TextCleanerTests(unittest.TestCase):
    def test_clean_title_collapses_spaces(self) -> None:
        self.assertEqual(clean_title("  urgent   follow up  "), "Urgent Follow Up")

    def test_clean_words_lowercases_and_splits(self) -> None:
        self.assertEqual(clean_words(" Billing   Issue "), ["billing", "issue"])

    def test_clean_title_rejects_blank_text(self) -> None:
        with self.assertRaises(ValueError):
            clean_title("   ")
''',
    }


def write_capstone_project(project_slug: str = PROJECT_SLUG) -> Path:
    project_dir = safe_project_dir(project_slug)
    for relative_path, content in package_files(project_dir).items():
        file_path = project_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
    report = build_layout_report(project_dir)
    (project_dir / "layout-report.json").write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return project_dir


def import_public_api(project_dir: Path) -> tuple[object, ...]:
    with temporary_import_path(project_dir / "src"):
        package = importlib.import_module(PACKAGE_NAME)
        return tuple(getattr(package, name) for name in package.__all__)


def build_layout_report(project_dir: Path) -> LayoutReport:
    files_created = tuple(
        sorted(str(path.relative_to(project_dir)).replace("\\", "/") for path in project_dir.rglob("*") if path.is_file())
    )
    with temporary_import_path(project_dir / "src"):
        package = importlib.import_module(PACKAGE_NAME)
        public_exports = tuple(package.__all__)
    checks = (
        "src package exists",
        "tests folder exists",
        "public exports import successfully",
        "generated report stays local",
    )
    return LayoutReport(
        project_slug=project_dir.name,
        package_name=PACKAGE_NAME,
        files_created=files_created,
        public_exports=public_exports,
        checks=checks,
    )


def run_demo() -> Path:
    project_dir = write_capstone_project()
    clean_title, clean_words = import_public_api(project_dir)
    print(clean_title("  delayed    invoice response "))
    print(clean_words("  Delayed    Invoice Response "))
    print(f"Wrote package-shaped project to {project_dir}")
    return project_dir


class PackageLayoutCapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.project_dir = write_capstone_project()

    def test_safe_project_dir_rejects_path_escape(self) -> None:
        with self.assertRaises(ValueError):
            safe_project_dir("../outside")

    def test_expected_files_exist(self) -> None:
        expected = {
            "README.md",
            f"src/{PACKAGE_NAME}/__init__.py",
            f"src/{PACKAGE_NAME}/cleanup.py",
            "tests/test_cleanup.py",
            "layout-report.json",
        }
        actual = {str(path.relative_to(self.project_dir)).replace("\\", "/") for path in self.project_dir.rglob("*") if path.is_file()}
        self.assertTrue(expected.issubset(actual))

    def test_public_api_exports_expected_names(self) -> None:
        report = build_layout_report(self.project_dir)
        self.assertEqual(report.public_exports, ("clean_title", "clean_words"))

    def test_clean_title_collapses_spaces(self) -> None:
        clean_title, _clean_words = import_public_api(self.project_dir)
        self.assertEqual(clean_title("  account   review "), "Account Review")

    def test_clean_words_lowercases_words(self) -> None:
        _clean_title, clean_words = import_public_api(self.project_dir)
        self.assertEqual(clean_words(" Support   Ticket "), ["support", "ticket"])

    def test_blank_title_is_rejected(self) -> None:
        clean_title, _clean_words = import_public_api(self.project_dir)
        with self.assertRaises(ValueError):
            clean_title("   ")

    def test_tests_folder_is_not_inside_package(self) -> None:
        self.assertFalse((self.project_dir / "src" / PACKAGE_NAME / "tests").exists())
        self.assertTrue((self.project_dir / "tests").exists())

    def test_layout_report_contains_local_checks(self) -> None:
        report_path = self.project_dir / "layout-report.json"
        data = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertIn("generated report stays local", data["checks"])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create and test a package-shaped utility scaffold.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["package-layout-capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return
    run_demo()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Calling a folder a package without testing the import.
- Exporting internal helpers from `__init__.py`.
- Writing tests that import implementation files directly instead of the public package.
- Publishing or installing before the layout and API are reviewable.
- Letting generated reports include private paths or real customer data.

## 💡 Reminder

This capstone proves shape and behavior. Publishing is a later responsibility.

## 🧼 Clean-Code Lens

- Keep public API functions small and validated.
- Keep internal helpers prefixed with `_`.
- Keep scaffold generation inside a controlled `generated/` directory.
- Keep tests standard-library-only and deterministic.
- Keep layout reports factual and free of secrets.

## 🧪 Practice Tasks

1. Add `clean_summary()` as a third public function.
2. Add a test that confirms no exported name starts with `_`.
3. Extend `layout-report.json` with a `quality_notes` field.
4. Add a README usage example without adding publishing instructions.
5. Explain what Month 03 should add before this becomes build-ready.

## ✅ Knowledge Check

1. What does the capstone create under `src/`?
2. Why does the capstone keep `tests/` outside the package folder?
3. What does `layout-report.json` help reviewers see?
4. Why is `clean_words()` part of the public API?
5. What packaging work is intentionally left for later months?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: text_cleaner package, outside behavior tests, review evidence, exported user function, pyproject/build/install later
  WATCH: package-shaped does not mean published
END

PRACTICE
BEGIN
  ADD: clean_summary export, private-name check, report field, README example, Month 03 metadata note
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python 3.14 documentation: The import system](https://docs.python.org/3.14/reference/import.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

## 🧭 Takeaways

- A package-shaped project has a clear import package under `src/`.
- Public API exports should be deliberate and tested.
- Tests should exercise behavior through the user-facing package boundary.
- Generated reports should stay local and privacy-safe.
- Month 02 prepares the project shape that Month 03 metadata can describe.
