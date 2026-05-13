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
