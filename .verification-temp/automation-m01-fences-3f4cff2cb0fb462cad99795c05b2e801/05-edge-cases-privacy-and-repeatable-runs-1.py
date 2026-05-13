from __future__ import annotations

import json
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


def is_hidden(path: Path) -> bool:
    return path.name.startswith(".")


def safe_display_name(path: Path) -> str:
    return path.name


def summarize_plan(plan: list[PlannedMove], *, dry_run: bool) -> dict[str, object]:
    categories: dict[str, int] = {}
    skipped_names: list[str] = []

    for move in plan:
        categories[move.category] = categories.get(move.category, 0) + 1
        if is_hidden(move.source):
            skipped_names.append(safe_display_name(move.source))

    notes = []
    if skipped_names:
        notes.append("Hidden files require an explicit policy before movement.")
    if len(plan) > 50:
        notes.append("Large plans should be reviewed carefully before apply mode.")

    return {
        "dry_run": dry_run,
        "planned": len(plan),
        "categories": categories,
        "hidden_files_seen": len(skipped_names),
        "example_skipped_names": skipped_names[:3],
        "notes": notes,
    }


def write_report(report: dict[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class ReportingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l05"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_summary_counts_categories_and_hidden_files(self) -> None:
        plan = [
            PlannedMove(Path("incoming/report.pdf"), Path("organized/documents/report.pdf"), "documents"),
            PlannedMove(Path("incoming/.secret.txt"), Path("organized/documents/.secret.txt"), "documents"),
            PlannedMove(Path("incoming/photo.png"), Path("organized/images/photo.png"), "images"),
        ]
        report = summarize_plan(plan, dry_run=True)
        self.assertEqual(3, report["planned"])
        self.assertEqual({"documents": 2, "images": 1}, report["categories"])
        self.assertEqual(1, report["hidden_files_seen"])
        self.assertIn("Hidden files", report["notes"][0])

    def test_report_writes_json(self) -> None:
        report_path = self.workspace / "reports" / "run-report.json"
        write_report({"dry_run": True, "planned": 0}, report_path)
        loaded = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertTrue(loaded["dry_run"])


if __name__ == "__main__":
    unittest.main()
