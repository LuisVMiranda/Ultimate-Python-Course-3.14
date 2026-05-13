from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CleanupRequest:
    workspace: Path
    stale_days: int
    apply: bool = False


@dataclass(frozen=True)
class CleanupPlan:
    status: str
    files_to_remove: tuple[Path, ...]
    reason: str


def build_cleanup_plan(request: CleanupRequest, files: tuple[Path, ...]) -> CleanupPlan:
    if request.stale_days < 1:
        return CleanupPlan("blocked", (), "stale_days must be positive")

    workspace = request.workspace.resolve()
    if workspace.anchor == str(workspace):
        return CleanupPlan("blocked", (), "refusing filesystem root")

    approved: list[Path] = []
    for file_path in files:
        resolved = file_path.resolve()
        if not resolved.is_relative_to(workspace):
            return CleanupPlan("blocked", (), "file outside workspace")
        if resolved.name.endswith(".tmp"):
            approved.append(resolved)

    status = "ready-to-apply" if request.apply else "dry-run"
    return CleanupPlan(status, tuple(approved), "safe preview built")


class RiskModelTests(unittest.TestCase):
    def test_dry_run_does_not_need_apply_permission(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        files = (workspace / "cache.tmp", workspace / "keep.txt")

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7), files)

        self.assertEqual(plan.status, "dry-run")
        self.assertEqual(len(plan.files_to_remove), 1)

    def test_apply_has_explicit_status(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        files = (workspace / "cache.tmp",)

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7, apply=True), files)

        self.assertEqual(plan.status, "ready-to-apply")

    def test_outside_file_blocks_whole_plan(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        outside = Path(".verification-temp") / "other" / "cache.tmp"

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7), (outside,))

        self.assertEqual(plan.status, "blocked")
        self.assertEqual(plan.files_to_remove, ())


if __name__ == "__main__":
    unittest.main()
