from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass(frozen=True)
class CleanupPlan:
    folder: Path
    pattern: str
    dry_run: bool
    max_files: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Preview a fictional cleanup job.")
    parser.add_argument("--folder", required=True, type=Path)
    parser.add_argument("--pattern", default="*.tmp")
    parser.add_argument("--max-files", type=int, default=10)
    parser.add_argument("--apply", action="store_true", help="Apply the cleanup instead of previewing.")
    return parser


def build_plan(namespace: argparse.Namespace) -> CleanupPlan:
    if namespace.max_files < 1:
        raise ValueError("max-files must be at least 1")
    return CleanupPlan(
        folder=namespace.folder,
        pattern=namespace.pattern,
        dry_run=not namespace.apply,
        max_files=namespace.max_files,
    )


def describe_plan(plan: CleanupPlan) -> str:
    mode = "DRY RUN" if plan.dry_run else "APPLY"
    return f"{mode}: scan {plan.folder.name} for {plan.pattern} up to {plan.max_files} file(s)"


def main(arguments: list[str]) -> int:
    parser = build_parser()
    namespace = parser.parse_args(arguments)
    try:
        plan = build_plan(namespace)
    except ValueError as error:
        print(f"error: {error}")
        return 2
    print(describe_plan(plan))
    return 0


def test_parser_defaults_to_dry_run() -> None:
    namespace = build_parser().parse_args(["--folder", "downloads"])
    plan = build_plan(namespace)

    assert plan == CleanupPlan(Path("downloads"), "*.tmp", True, 10)


def test_parser_apply_flag_switches_mode() -> None:
    namespace = build_parser().parse_args(
        ["--folder", "downloads", "--pattern", "*.log", "--max-files", "3", "--apply"]
    )
    plan = build_plan(namespace)

    assert plan.pattern == "*.log"
    assert plan.max_files == 3
    assert plan.dry_run is False


def test_main_prints_preview_summary(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--folder", "downloads", "--pattern", "*.csv"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "DRY RUN" in captured.out
    assert "downloads" in captured.out


def test_main_returns_error_for_invalid_limit(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--folder", "downloads", "--max-files", "0"])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "max-files must be at least 1" in captured.out


def test_parser_rejects_missing_required_folder() -> None:
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args([])

    assert error.value.code == 2


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))