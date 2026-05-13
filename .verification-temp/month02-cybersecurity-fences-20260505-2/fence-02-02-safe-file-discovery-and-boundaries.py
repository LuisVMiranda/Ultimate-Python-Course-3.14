from __future__ import annotations

import shutil
import unittest
from pathlib import Path


ALLOWED_SUFFIXES = {".py", ".txt", ".json"}
MAX_FILE_SIZE = 1_000_000
MAX_FILES = 100


def resolve_inside(root: Path, user_value: str) -> Path:
    base = root.resolve()
    target = (base / user_value).resolve()
    if target != base and base not in target.parents:
        raise ValueError(f"path escapes workspace: {user_value}")
    return target


def discover_files(root: Path) -> list[Path]:
    base = root.resolve()
    results: list[Path] = []

    for path in sorted(base.rglob("*")):
        if len(results) >= MAX_FILES:
            raise RuntimeError("file limit reached; narrow the workspace")
        if not path.is_file():
            continue
        resolved = path.resolve()
        if base not in resolved.parents:
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_FILE_SIZE:
            continue
        results.append(resolved)

    return results


class SafeDiscoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson02")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir(parents=True)
        (self.workspace / "app.py").write_text("print('safe')\n", encoding="utf-8")
        (self.workspace / "notes.txt").write_text("review me\n", encoding="utf-8")
        (self.workspace / "private.bin").write_bytes(b"binary data")

    def test_discovers_only_allowed_suffixes(self) -> None:
        names = [path.name for path in discover_files(self.workspace)]
        self.assertEqual(names, ["app.py", "notes.txt"])

    def test_rejects_path_traversal(self) -> None:
        with self.assertRaises(ValueError):
            resolve_inside(self.workspace, "../outside.txt")

    def test_accepts_nested_relative_file(self) -> None:
        nested = self.workspace / "config"
        nested.mkdir()
        (nested / "service.json").write_text("{}", encoding="utf-8")
        resolved = resolve_inside(self.workspace, "config/service.json")
        self.assertTrue(resolved.is_file())


if __name__ == "__main__":
    unittest.main()
