from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScanConfig:
    workspace: Path
    source: Path
    mode: str
    limit: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="safe-scan",
        description="Validate a folder before scanning it.",
        allow_abbrev=False,
        color=False,
    )
    parser.add_argument("workspace", type=Path, help="Approved workspace root.")
    parser.add_argument("source", type=Path, help="Folder to scan inside the workspace.")
    parser.add_argument("--mode", choices=("preview", "write"), default="preview")
    parser.add_argument("--limit", type=int, default=50)
    return parser


def is_relative_to(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def validate_config(args: argparse.Namespace) -> ScanConfig:
    workspace = args.workspace.resolve()
    source = args.source.resolve()

    if not workspace.exists() or not workspace.is_dir():
        raise ValueError("Workspace must be an existing folder.")
    if not source.exists() or not source.is_dir():
        raise ValueError("Source must be an existing folder.")
    if not is_relative_to(source, workspace):
        raise ValueError("Source must stay inside the approved workspace.")
    if args.limit < 1 or args.limit > 500:
        raise ValueError("Limit must be between 1 and 500.")

    return ScanConfig(workspace=workspace, source=source, mode=args.mode, limit=args.limit)


if __name__ == "__main__":
    demo_root = Path(".verification-temp") / "automation-m03-l03"
    demo_source = demo_root / "reports"
    demo_source.mkdir(parents=True, exist_ok=True)
    parsed = build_parser().parse_args([str(demo_root), str(demo_source), "--limit", "10"])
    config = validate_config(parsed)
    print(config.mode)
    print(config.limit)
