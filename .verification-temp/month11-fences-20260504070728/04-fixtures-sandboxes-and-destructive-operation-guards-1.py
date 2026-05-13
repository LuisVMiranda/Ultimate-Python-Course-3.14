from __future__ import annotations

import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeleteResult:
    status: str
    removed: int
    reason: str


def require_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    target = candidate.resolve()
    if root.anchor == str(root):
        raise ValueError("workspace root is too broad")
    if not target.is_relative_to(root):
        raise ValueError("target is outside workspace")
    return target


def remove_generated_files(workspace: Path, files: tuple[Path, ...], apply: bool) -> DeleteResult:
    if not apply:
        return DeleteResult("dry-run", len(files), "no files removed")

    removed = 0
    for file_path in files:
        target = require_inside_workspace(workspace, file_path)
        if target.is_file() and target.name.endswith(".generated"):
            target.unlink()
            removed += 1
    return DeleteResult("applied", removed, "generated files removed")


class SandboxFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "month11-sandbox"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        self.generated = self.workspace / "report.generated"
        self.keep = self.workspace / "keep.txt"
        self.generated.write_text("synthetic report\n", encoding="utf-8", newline="\n")
        self.keep.write_text("synthetic note\n", encoding="utf-8", newline="\n")

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_dry_run_preserves_files(self) -> None:
        result = remove_generated_files(self.workspace, (self.generated,), apply=False)

        self.assertEqual(result.status, "dry-run")
        self.assertTrue(self.generated.exists())

    def test_apply_removes_only_generated_files(self) -> None:
        result = remove_generated_files(self.workspace, (self.generated, self.keep), apply=True)

        self.assertEqual(result.removed, 1)
        self.assertFalse(self.generated.exists())
        self.assertTrue(self.keep.exists())

    def test_outside_path_is_blocked(self) -> None:
        outside = Path(".verification-temp") / "outside.generated"
        outside.parent.mkdir(parents=True, exist_ok=True)
        outside.write_text("synthetic outside file\n", encoding="utf-8", newline="\n")

        with self.assertRaises(ValueError):
            remove_generated_files(self.workspace, (outside,), apply=True)

        self.assertTrue(outside.exists())
        outside.unlink()


if __name__ == "__main__":
    unittest.main()
