from __future__ import annotations

import argparse


def summarize_names(names: list[str]) -> str:
    cleaned = [name.strip() for name in names if name.strip()]
    return f"{len(cleaned)} names: {', '.join(cleaned)}"


def handle_summary(args: argparse.Namespace) -> int:
    print(summarize_names(args.names))
    return 0


def handle_count(args: argparse.Namespace) -> int:
    cleaned = [name for name in args.names if name.strip()]
    print(len(cleaned))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nametool",
        description="Demonstrate small reusable subcommands.",
        allow_abbrev=False,
        color=False,
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    summary = subcommands.add_parser("summary", help="Show a readable name summary.")
    summary.add_argument("names", nargs="+")
    summary.set_defaults(handler=handle_summary)

    count = subcommands.add_parser("count", help="Count non-empty names.")
    count.add_argument("names", nargs="+")
    count.set_defaults(handler=handle_count)

    return parser


def main(arguments: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(arguments)
    return args.handler(args)


if __name__ == "__main__":
    exit_code = main(["summary", "Ana", "Ben"])
    print(f"Exit code: {exit_code}")
