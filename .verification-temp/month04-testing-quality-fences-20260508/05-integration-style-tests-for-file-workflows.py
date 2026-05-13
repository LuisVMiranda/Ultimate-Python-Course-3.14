from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from shutil import move

import pytest


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path


@dataclass(frozen=True)
class WorkflowResult:
    moves: list[PlannedMove]
    skipped: list[str]
    applied: bool


def category_for(path: Path) -> str:
    if path.is_dir():
        return "skip-folder"
    if path.name.startswith("."):
        return "skip-hidden"
    suffix = path.suffix.lower().lstrip(".")
    return suffix if suffix else "no-extension"


def plan_organization(folder: Path) -> WorkflowResult:
    moves: list[PlannedMove] = []
    skipped: list[str] = []
    for item in sorted(folder.iterdir(), key=lambda path: path.name.lower()):
        category = category_for(item)
        if category.startswith("skip-"):
            skipped.append(f"{item.name}: {category}")
            continue
        destination = folder / "organized" / category / item.name
        if destination.exists():
            skipped.append(f"{item.name}: destination exists")
            continue
        moves.append(PlannedMove(item, destination))
    return WorkflowResult(moves, skipped, False)


def apply_plan(result: WorkflowResult) -> WorkflowResult:
    for planned in result.moves:
        planned.destination.parent.mkdir(parents=True, exist_ok=True)
        move(str(planned.source), str(planned.destination))
    return WorkflowResult(result.moves, result.skipped, True)


def summarize(result: WorkflowResult) -> str:
    mode = "applied" if result.applied else "planned"
    return f"{len(result.moves)} move(s) {mode}; {len(result.skipped)} skipped"


def test_plan_organization_keeps_workflow_dry_run(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / "readme").write_text("notes\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")
    (tmp_path / "nested").mkdir()

    result = plan_organization(tmp_path)

    assert summarize(result) == "2 move(s) planned; 2 skipped"
    assert [move.destination.relative_to(tmp_path).as_posix() for move in result.moves] == [
        "organized/csv/invoice.csv",
        "organized/no-extension/readme",
    ]
    assert (tmp_path / "invoice.csv").exists()
    assert (tmp_path / "readme").exists()


def test_apply_plan_moves_files_and_preserves_skipped_entries(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")

    planned = plan_organization(tmp_path)
    applied = apply_plan(planned)

    assert summarize(applied) == "1 move(s) applied; 1 skipped"
    assert not (tmp_path / "invoice.csv").exists()
    assert (tmp_path / "organized" / "csv" / "invoice.csv").read_text(encoding="utf-8").startswith("id,total")
    assert (tmp_path / ".env").exists()


def test_plan_skips_existing_destination(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("new\n", encoding="utf-8")
    destination = tmp_path / "organized" / "csv" / "invoice.csv"
    destination.parent.mkdir(parents=True)
    destination.write_text("old\n", encoding="utf-8")

    result = plan_organization(tmp_path)

    assert result.moves == []
    assert result.skipped == ["invoice.csv: destination exists", "organized: skip-folder"]
    assert destination.read_text(encoding="utf-8") == "old\n"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))