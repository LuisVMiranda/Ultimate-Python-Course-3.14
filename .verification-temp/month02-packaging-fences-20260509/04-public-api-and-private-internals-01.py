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
