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
