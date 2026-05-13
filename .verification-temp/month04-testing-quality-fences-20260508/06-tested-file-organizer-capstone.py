from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from shutil import move

import pytest


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path


@dataclass(frozen=True)
class OrganizeResult:
    moves: list[PlannedMove]
    skipped: list[str]
    applied: bool


def bucket_for(path: Path) -> str | None:
    if path.is_dir():
        return None
    if path.name.startswith("."):
        return None
    suffix = path.suffix.lower().lstrip(".")
    return suffix if suffix else "no-extension"


def plan_moves(folder: Path, *, output_folder_name: str = "organized") -> OrganizeResult:
    if not folder.exists():
        raise FileNotFoundError(f"{folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")

    output_root = folder / output_folder_name
    moves: list[PlannedMove] = []
    skipped: list[str] = []

    for item in sorted(folder.iterdir(), key=lambda path: path.name.lower()):
        if item == output_root:
            skipped.append(f"{item.name}: output folder")
            continue
        bucket = bucket_for(item)
        if bucket is None:
            skipped.append(f"{item.name}: not an ordinary visible file")
            continue
        destination = output_root / bucket / item.name
        if destination.exists():
            skipped.append(f"{item.name}: destination exists")
            continue
        moves.append(PlannedMove(item, destination))

    return OrganizeResult(moves, skipped, False)


def apply_moves(result: OrganizeResult) -> OrganizeResult:
    for planned in result.moves:
        planned.destination.parent.mkdir(parents=True, exist_ok=True)
        move(str(planned.source), str(planned.destination))
    return OrganizeResult(result.moves, result.skipped, True)


def summarize(result: OrganizeResult) -> str:
    mode = "APPLIED" if result.applied else "DRY RUN"
    return f"{mode}: {len(result.moves)} move(s), {len(result.skipped)} skipped"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safely organize files by extension.")
    parser.add_argument("--folder", required=True, type=Path)
    parser.add_argument("--apply", action="store_true", help="Move files instead of previewing the plan.")
    return parser


def main(arguments: list[str]) -> int:
    parser = build_parser()
    namespace = parser.parse_args(arguments)
    try:
        planned = plan_moves(namespace.folder)
        result = apply_moves(planned) if namespace.apply else planned
    except (FileNotFoundError, NotADirectoryError, OSError) as error:
        print(f"error: {error}")
        return 2
    print(summarize(result))
    for skipped in result.skipped:
        print(f"skip: {skipped}")
    return 0


@pytest.fixture
def sample_downloads(tmp_path: Path) -> Path:
    (tmp_path / "invoice.csv").write_text("id,total\n1,50\n", encoding="utf-8")
    (tmp_path / "notes.TXT").write_text("follow up\n", encoding="utf-8")
    (tmp_path / "README").write_text("plain file\n", encoding="utf-8")
    (tmp_path / ".env").write_text("fake=true\n", encoding="utf-8")
    (tmp_path / "folder").mkdir()
    return tmp_path


def test_plan_moves_files_by_extension_without_applying(sample_downloads: Path) -> None:
    result = plan_moves(sample_downloads)

    assert summarize(result) == "DRY RUN: 3 move(s), 2 skipped"
    assert [move.destination.relative_to(sample_downloads).as_posix() for move in result.moves] == [
        "organized/csv/invoice.csv",
        "organized/txt/notes.TXT",
        "organized/no-extension/README",
    ]
    assert (sample_downloads / "invoice.csv").exists()
    assert (sample_downloads / "notes.TXT").exists()


def test_apply_moves_only_planned_files(sample_downloads: Path) -> None:
    result = apply_moves(plan_moves(sample_downloads))

    assert summarize(result) == "APPLIED: 3 move(s), 2 skipped"
    assert (sample_downloads / "organized" / "csv" / "invoice.csv").exists()
    assert (sample_downloads / "organized" / "txt" / "notes.TXT").exists()
    assert (sample_downloads / ".env").exists()
    assert (sample_downloads / "folder").is_dir()


def test_plan_skips_existing_destination(tmp_path: Path) -> None:
    (tmp_path / "invoice.csv").write_text("new\n", encoding="utf-8")
    existing = tmp_path / "organized" / "csv" / "invoice.csv"
    existing.parent.mkdir(parents=True)
    existing.write_text("old\n", encoding="utf-8")

    result = plan_moves(tmp_path)

    assert result.moves == []
    assert "invoice.csv: destination exists" in result.skipped
    assert existing.read_text(encoding="utf-8") == "old\n"


def test_main_defaults_to_dry_run(
    sample_downloads: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--folder", str(sample_downloads)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "DRY RUN" in captured.out
    assert (sample_downloads / "invoice.csv").exists()


def test_main_apply_moves_files(
    sample_downloads: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["--folder", str(sample_downloads), "--apply"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "APPLIED" in captured.out
    assert (sample_downloads / "organized" / "csv" / "invoice.csv").exists()


def test_main_reports_missing_folder(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    exit_code = main(["--folder", str(tmp_path / "missing")])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "does not exist" in captured.out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))