from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


SKIP_NAMES = {".git", "__pycache__", "node_modules", ".venv"}


@dataclass(frozen=True)
class ScanEntry:
    relative_path: str
    kind: str
    size_bytes: int


def depth_from(root: Path, directory: Path) -> int:
    relative = directory.relative_to(root)
    if str(relative) == ".":
        return 0
    return len(relative.parts)


def scan_tree(root: Path, max_depth: int, max_entries: int) -> list[ScanEntry]:
    if max_depth < 0:
        raise ValueError("max_depth must be zero or greater")
    if max_entries < 1:
        raise ValueError("max_entries must be at least one")

    resolved_root = root.resolve()
    entries: list[ScanEntry] = []

    for directory, dirnames, filenames in resolved_root.walk(follow_symlinks=False):
        current_depth = depth_from(resolved_root, directory)
        dirnames[:] = [
            name for name in sorted(dirnames)
            if name not in SKIP_NAMES and current_depth < max_depth
        ]

        names = [(name, "directory") for name in dirnames]
        names.extend((name, "file") for name in sorted(filenames))

        for name, kind_hint in names:
            path = directory / name
            try:
                relative = path.relative_to(resolved_root)
                size = path.lstat().st_size
                kind = "symlink" if path.is_symlink() else kind_hint
            except OSError:
                continue
            entries.append(ScanEntry(relative.as_posix(), kind, size))
            if len(entries) >= max_entries:
                return entries

    return entries


class ScanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("server-audit-scan-lab")
        if self.root.exists():
            shutil.rmtree(self.root)
        (self.root / "app" / "logs").mkdir(parents=True)
        (self.root / ".git").mkdir()
        (self.root / "app" / "service.py").write_text("print('ok')\n", encoding="utf-8")
        (self.root / "app" / "logs" / "today.log").write_text("ready\n", encoding="utf-8")
        (self.root / ".git" / "config").write_text("ignored\n", encoding="utf-8")

    def test_scan_skips_configured_names(self) -> None:
        paths = [entry.relative_path for entry in scan_tree(self.root, max_depth=3, max_entries=20)]
        self.assertIn("app", paths)
        self.assertNotIn(".git", paths)
        self.assertNotIn(".git/config", paths)

    def test_scan_respects_depth(self) -> None:
        paths = [entry.relative_path for entry in scan_tree(self.root, max_depth=1, max_entries=20)]
        self.assertIn("app/service.py", paths)
        self.assertNotIn("app/logs/today.log", paths)

    def test_scan_respects_entry_limit(self) -> None:
        entries = scan_tree(self.root, max_depth=3, max_entries=2)
        self.assertEqual(len(entries), 2)
        json.dumps([asdict(entry) for entry in entries])


if __name__ == "__main__":
    unittest.main()