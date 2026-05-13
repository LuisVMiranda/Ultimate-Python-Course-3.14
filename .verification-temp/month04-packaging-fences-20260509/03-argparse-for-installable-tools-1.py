from __future__ import annotations

import argparse
import json
from pathlib import Path


SAFE_OUTPUT_ROOT = Path("generated/month04-argparse-output")
SAMPLE_ROWS = [
    {"team": "billing", "open": 4},
    {"team": "platform", "open": 7},
    {"team": "support", "open": 2},
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-report",
        description="Write a fictional support-ticket report.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=3, help="Maximum number of teams to include.")
    parser.add_argument("--output", default="report.txt", help="Output file name inside generated output.")
    return parser


def safe_output_path(file_name: str) -> Path:
    candidate = (SAFE_OUTPUT_ROOT / file_name).resolve()
    root = SAFE_OUTPUT_ROOT.resolve()
    if root != candidate and root not in candidate.parents:
        raise ValueError("output must stay inside generated/month04-argparse-output")
    if candidate.suffix.lower() not in {".txt", ".json"}:
        raise ValueError("output must end with .txt or .json")
    return candidate


def render_rows(rows: list[dict[str, int | str]], report_format: str) -> str:
    if report_format == "json":
        return json.dumps(rows, indent=2, sort_keys=True)
    return "\n".join(f"{row['team']}: {row['open']} open" for row in rows)


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.limit < 1:
        print("error: --limit must be at least 1")
        return 2

    try:
        output_path = safe_output_path(args.output)
    except ValueError as error:
        print(f"error: {error}")
        return 2

    rows = SAMPLE_ROWS[: args.limit]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_rows(rows, args.format) + "\n", encoding="utf-8")
    print(f"wrote: {output_path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())