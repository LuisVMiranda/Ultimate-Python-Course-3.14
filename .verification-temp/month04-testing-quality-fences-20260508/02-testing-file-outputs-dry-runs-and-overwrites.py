from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass(frozen=True)
class WriteResult:
    path: Path
    content: str
    written: bool


def build_summary_report(rows: list[tuple[str, int]]) -> str:
    if not rows:
        return "No records were selected.\n"
    lines = ["Category Summary", "================"]
    for category, count in rows:
        if count < 0:
            raise ValueError("count cannot be negative")
        lines.append(f"{category}: {count}")
    return "\n".join(lines) + "\n"


def write_summary_report(
    folder: Path,
    filename: str,
    rows: list[tuple[str, int]],
    *,
    dry_run: bool = True,
    overwrite: bool = False,
) -> WriteResult:
    if not filename.endswith(".txt"):
        raise ValueError("filename must end with .txt")

    content = build_summary_report(rows)
    output_path = folder / filename

    if dry_run:
        return WriteResult(output_path, content, False)

    folder.mkdir(parents=True, exist_ok=True)
    if output_path.exists() and not overwrite:
        raise FileExistsError(f"{filename} already exists")
    output_path.write_text(content, encoding="utf-8")
    return WriteResult(output_path, content, True)


def test_dry_run_returns_preview_without_writing(tmp_path: Path) -> None:
    result = write_summary_report(
        tmp_path,
        "summary.txt",
        [("Billing", 3), ("Access", 2)],
        dry_run=True,
    )

    assert result.written is False
    assert result.path == tmp_path / "summary.txt"
    assert "Billing: 3" in result.content
    assert not result.path.exists()


def test_write_creates_report_file(tmp_path: Path) -> None:
    result = write_summary_report(
        tmp_path,
        "summary.txt",
        [("Hardware", 1)],
        dry_run=False,
    )

    assert result.written is True
    assert result.path.read_text(encoding="utf-8") == result.content


def test_refuses_to_overwrite_by_default(tmp_path: Path) -> None:
    existing = tmp_path / "summary.txt"
    existing.write_text("original\n", encoding="utf-8")

    with pytest.raises(FileExistsError, match="summary.txt already exists"):
        write_summary_report(tmp_path, "summary.txt", [("Billing", 1)], dry_run=False)

    assert existing.read_text(encoding="utf-8") == "original\n"


def test_overwrite_requires_explicit_permission(tmp_path: Path) -> None:
    existing = tmp_path / "summary.txt"
    existing.write_text("original\n", encoding="utf-8")

    write_summary_report(
        tmp_path,
        "summary.txt",
        [("Billing", 4)],
        dry_run=False,
        overwrite=True,
    )

    assert existing.read_text(encoding="utf-8").endswith("Billing: 4\n")


def test_rejects_negative_counts_before_writing(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="count cannot be negative"):
        write_summary_report(tmp_path, "summary.txt", [("Billing", -1)], dry_run=False)

    assert not (tmp_path / "summary.txt").exists()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))