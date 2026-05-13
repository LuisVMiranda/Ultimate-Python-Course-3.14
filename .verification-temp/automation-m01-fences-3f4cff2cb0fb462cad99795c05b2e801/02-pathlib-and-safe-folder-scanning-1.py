from __future__ import annotations

import shutil
import unittest
from pathlib import Path


def resolve_inside(path: Path, allowed_root: Path) -> Path:
    root = allowed_root.resolve()
    resolved = path.resolve()

    if resolved != root and root not in resolved.parents:
        raise ValueError(f"Path is outside the allowed workspace: {resolved}")
    return resolved


def validated_folder(folder: Path, allowed_root: Path) -> Path:
    resolved = resolve_inside(folder, allowed_root)
    if not resolved.exists():
        raise FileNotFoundError(f"Folder does not exist: {resolved}")
    if not resolved.is_dir():
        raise NotADirectoryError(f"Expected a folder: {resolved}")
    return resolved


def scan_direct_files(folder: Path, allowed_root: Path) -> list[Path]:
    safe_folder = validated_folder(folder, allowed_root)
    return sorted(
        [path for path in safe_folder.iterdir() if path.is_file()],
        key=lambda item: item.name.lower(),
    )


class SafeScanningTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l02"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        self.incoming = self.workspace / "incoming"
        self.incoming.mkdir()
        (self.incoming / "budget.csv").write_text("team,total\nops,10\n", encoding="utf-8")
        (self.incoming / "photo.JPG").write_text("fake image", encoding="utf-8")
        (self.incoming / "nested").mkdir()

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_scan_direct_files_inside_workspace(self) -> None:
        files = scan_direct_files(self.incoming, self.workspace)
        self.assertEqual(["budget.csv", "photo.JPG"], [path.name for path in files])

    def test_rejects_outside_workspace(self) -> None:
        outside = self.workspace.resolve().parent
        with self.assertRaisesRegex(ValueError, "outside"):
            scan_direct_files(outside, self.workspace)


if __name__ == "__main__":
    unittest.main()
