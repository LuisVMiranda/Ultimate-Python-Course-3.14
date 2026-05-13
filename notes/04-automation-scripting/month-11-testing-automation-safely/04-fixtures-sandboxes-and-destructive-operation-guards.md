# Fixtures, Sandboxes, And Destructive-Operation Guards

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build safe test fixtures for automation scripts.
- Use sandbox folders to test real file behavior without touching private files.
- Add guards that block destructive operations.
- Verify that output paths stay inside an approved workspace.
- Clean up generated test data without relying on personal folders.

## 🧠 Layman Explanation

A sandbox is a practice area with padded walls. Your automation can create, move, or delete test files there, but it cannot reach the real office documents outside the practice area.

> Key mental model: if a test must touch the filesystem, make the filesystem small, synthetic, and fenced.

## 🌍 Why This Matters

Some automation behavior cannot be fully tested with fake lists. You may need to prove that a report file is written, a folder is created, or a stale cache file is removed. Professional tests do that in a controlled fixture folder, with guards that refuse dangerous roots and outside paths.

## 📚 Concept Walkthrough

| Fixture Piece | Purpose | Safety Rule |
|---|---|---|
| Sandbox root | Approved test workspace | created under a known temp or verification folder |
| Synthetic files | Safe data for tests | no customer or personal content |
| Path guard | Boundary check | path must resolve inside sandbox |
| Apply flag | Mutation permission | no delete without explicit apply |
| Cleanup | Remove generated data | only delete the known sandbox |

Destructive-operation guards should be tested like regular features. A delete helper that has no tests for roots, outside paths, and dry-run behavior is not ready.

## 💻 Code Example

```python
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
```

The fixture creates only synthetic files under `.verification-temp`. The guard resolves paths before deleting and refuses anything outside the approved workspace.

## ⚠️ Common Mistakes

- Running tests against a real downloads, desktop, or documents folder.
- Deleting cleanup folders with a path that was assembled from unchecked input.
- Forgetting to test dry-run preservation.
- Allowing symlink or relative-path tricks to escape the workspace.
- Using fixture data copied from private production files.

## 💡 Reminder

A filesystem test is acceptable when the workspace is synthetic, bounded, and guarded.

## 🧼 Clean-Code Lens

- Resolve paths before comparing boundaries.
- Keep destructive helpers small and easy to review.
- Use explicit suffixes or markers for generated files.
- Keep setup and cleanup focused on one known folder.
- Test that blocked operations leave files untouched.

## 🧪 Practice Tasks

1. Add a test for a nested generated file.
2. Add a rule that refuses files larger than a configured size.
3. Add a JSON evidence report for dry-run and apply results.
4. Replace `.verification-temp` with `tempfile.TemporaryDirectory()` and compare tradeoffs.
5. Write a guard for report output paths as well as delete targets.

## ✅ Knowledge Check

1. Why should fixture files be synthetic?
2. Why does the path guard call `.resolve()`?
3. What does the dry-run test prove?
4. Why does the delete helper check the `.generated` suffix?
5. What should happen to an outside file after a blocked delete attempt?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: sandbox root, resolve, is_relative_to, apply flag, generated suffix
  WATCH: real folders, unchecked cleanup, private files, outside targets
  REVIEW: dry-run preserves, apply removes one, blocked outside path
END
```

## 🔗 Resources

- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Official Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Real filesystem tests belong inside small synthetic sandboxes.
- Destructive-operation guards are production features and test targets.
- Blocked operations should leave evidence and leave real data untouched.
