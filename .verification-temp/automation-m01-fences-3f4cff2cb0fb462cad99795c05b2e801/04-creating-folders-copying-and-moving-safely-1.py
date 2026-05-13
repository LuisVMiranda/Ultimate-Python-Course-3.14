from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path
    category: str


@dataclass(frozen=True)
class ApplyResult:
    moved: int
    skipped: int
    dry_run: bool


def apply_move_plan(plan: list[PlannedMove], *, apply: bool) -> ApplyResult:
    if not apply:
        return ApplyResult(moved=0, skipped=len(plan), dry_run=True)

    moved = 0
    skipped = 0
    for move in plan:
        if not move.source.exists() or not move.source.is_file():
            skipped += 1
            continue
        if move.destination.exists():
            skipped += 1
            continue

        move.destination.parent.mkdir(parents=True, exist_ok=True)
        move.source.rename(move.destination)
        moved += 1

    return ApplyResult(moved=moved, skipped=skipped, dry_run=False)


class ApplyPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "automation-m01-l04"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.source = self.workspace / "incoming"
        self.output = self.workspace / "organized"
        self.source.mkdir(parents=True)
        (self.source / "invoice.pdf").write_text("invoice", encoding="utf-8")
        self.plan = [
            PlannedMove(
                source=self.source / "invoice.pdf",
                destination=self.output / "documents" / "invoice.pdf",
                category="documents",
            )
        ]

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_dry_run_does_not_create_destination(self) -> None:
        result = apply_move_plan(self.plan, apply=False)
        self.assertTrue(result.dry_run)
        self.assertTrue((self.source / "invoice.pdf").exists())
        self.assertFalse((self.output / "documents" / "invoice.pdf").exists())

    def test_apply_moves_file_and_creates_folder(self) -> None:
        result = apply_move_plan(self.plan, apply=True)
        self.assertFalse(result.dry_run)
        self.assertEqual(1, result.moved)
        self.assertFalse((self.source / "invoice.pdf").exists())
        self.assertTrue((self.output / "documents" / "invoice.pdf").exists())

    def test_apply_skips_existing_destination(self) -> None:
        destination = self.output / "documents" / "invoice.pdf"
        destination.parent.mkdir(parents=True)
        destination.write_text("existing", encoding="utf-8")
        result = apply_move_plan(self.plan, apply=True)
        self.assertEqual(0, result.moved)
        self.assertEqual(1, result.skipped)
        self.assertTrue((self.source / "invoice.pdf").exists())


if __name__ == "__main__":
    unittest.main()
