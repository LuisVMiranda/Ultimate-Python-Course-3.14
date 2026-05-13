from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


CATEGORY_BY_SUFFIX = {
    ".csv": "data",
    ".json": "data",
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".pdf": "documents",
    ".txt": "documents",
}


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


def category_for_file(path: Path) -> str:
    return CATEGORY_BY_SUFFIX.get(path.suffix.lower(), "other")


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    parent = destination.parent
    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while True:
        candidate = parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def plan_one_file(source: Path, output_folder: Path) -> PlannedMove:
    category = category_for_file(source)
    destination = unique_destination(output_folder / category / source.name)
    return PlannedMove(source=source, destination=destination, category=category)


def build_move_plan(source_folder: Path, output_folder: Path) -> list[PlannedMove]:
    files = sorted([path for path in source_folder.iterdir() if path.is_file()], key=lambda item: item.name.lower())
    return [plan_one_file(path, output_folder) for path in files]


def render_dry_run(plan: list[PlannedMove]) -> str:
    if not plan:
        return "No files would be moved."

    lines = ["DRY RUN - no files moved"]
    for move in plan:
        lines.append(f"{move.category}: {move.source.name} -> {move.destination}")
    return "\n".join(lines)


class MovePlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l03"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "incoming"
        self.output = self.workspace / "organized"
        self.source.mkdir(parents=True)
        (self.output / "documents").mkdir(parents=True)
        (self.source / "Report.PDF").write_text("new report", encoding="utf-8")
        (self.source / "events.csv").write_text("id,status\n1,open\n", encoding="utf-8")
        (self.output / "documents" / "Report.PDF").write_text("existing report", encoding="utf-8")

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_plan_categorizes_files(self) -> None:
        plan = build_move_plan(self.source, self.output)
        self.assertEqual(["data", "documents"], [move.category for move in plan])

    def test_existing_destination_gets_unique_name(self) -> None:
        plan = build_move_plan(self.source, self.output)
        report_move = next(move for move in plan if move.source.name == "Report.PDF")
        self.assertEqual("Report-1.PDF", report_move.destination.name)

    def test_dry_run_text_does_not_move_files(self) -> None:
        plan = build_move_plan(self.source, self.output)
        preview = render_dry_run(plan)
        self.assertIn("DRY RUN", preview)
        self.assertTrue((self.source / "Report.PDF").exists())


if __name__ == "__main__":
    unittest.main()
