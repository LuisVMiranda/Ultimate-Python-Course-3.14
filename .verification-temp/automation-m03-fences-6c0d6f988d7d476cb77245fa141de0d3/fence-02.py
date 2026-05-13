from __future__ import annotations

import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="folder-summary",
        description="Preview a folder summary without changing files.",
        allow_abbrev=False,
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("source", type=Path, help="Folder to inspect.")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format for the preview.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of file names to show.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show extra review details.",
    )
    return parser


def parse_demo(arguments: list[str]) -> argparse.Namespace:
    parser = build_parser()
    return parser.parse_args(arguments)


if __name__ == "__main__":
    args = parse_demo(["reports", "--format", "json", "--limit", "5", "--verbose"])
    print(args.source)
    print(args.format)
    print(args.limit)
    print(args.verbose)
