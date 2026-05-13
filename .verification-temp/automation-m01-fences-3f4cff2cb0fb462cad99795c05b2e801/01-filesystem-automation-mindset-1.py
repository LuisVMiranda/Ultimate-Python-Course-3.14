from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileInventoryItem:
    name: str
    suffix: str
    size_bytes: int


def inventory_folder(folder: Path) -> list[FileInventoryItem]:
    if not folder.exists():
        raise FileNotFoundError(f"Folder does not exist: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Expected a folder: {folder}")

    items: list[FileInventoryItem] = []
    for path in sorted(folder.iterdir(), key=lambda item: item.name.lower()):
        if path.is_file():
            items.append(
                FileInventoryItem(
                    name=path.name,
                    suffix=path.suffix.lower() or "[none]",
                    size_bytes=path.stat().st_size,
                )
            )
    return items


def format_inventory(items: list[FileInventoryItem]) -> str:
    if not items:
        return "No files found."

    lines = ["Name | Type | Size", "--- | --- | ---:"]
    for item in items:
        lines.append(f"{item.name} | {item.suffix} | {item.size_bytes}")
    return "\n".join(lines)


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l01"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        (self.workspace / "report.PDF").write_text("monthly report", encoding="utf-8")
        (self.workspace / "notes.txt").write_text("remember this", encoding="utf-8")
        (self.workspace / "archive").mkdir()

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_inventory_lists_only_files(self) -> None:
        items = inventory_folder(self.workspace)
        self.assertEqual(["notes.txt", "report.PDF"], [item.name for item in items])
        self.assertEqual([".txt", ".pdf"], [item.suffix for item in items])

    def test_format_inventory_is_readable(self) -> None:
        table = format_inventory(inventory_folder(self.workspace))
        self.assertIn("Name | Type | Size", table)
        self.assertIn("report.PDF | .pdf", table)


if __name__ == "__main__":
    unittest.main()
