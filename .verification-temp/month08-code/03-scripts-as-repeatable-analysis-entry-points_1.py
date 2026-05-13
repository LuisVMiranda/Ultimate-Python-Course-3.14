from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {"team", "tickets", "resolved"}


def analyze_support_csv(input_path: Path) -> pd.DataFrame:
    frame = pd.read_csv(input_path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    clean = frame.copy()
    clean["tickets"] = pd.to_numeric(clean["tickets"], errors="raise")
    clean["resolved"] = pd.to_numeric(clean["resolved"], errors="raise")
    clean["resolution_rate"] = clean["resolved"] / clean["tickets"]
    return clean.groupby("team", as_index=False).agg(
        tickets=("tickets", "sum"),
        resolved=("resolved", "sum"),
        average_resolution_rate=("resolution_rate", "mean"),
    )


def write_markdown_report(summary: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Support Resolution Report", ""]
    for row in summary.itertuples(index=False):
        lines.append(
            f"- {row.team}: {int(row.resolved)} of {int(row.tickets)} ticket(s) "
            f"resolved; average rate {row.average_resolution_rate:.1%}."
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a support resolution report.")
    parser.add_argument("--input", required=True, type=Path, help="Input CSV path.")
    parser.add_argument("--output", required=True, type=Path, help="Output Markdown path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        summary = analyze_support_csv(args.input)
        write_markdown_report(summary, args.output)
    except (OSError, ValueError) as error:
        parser.exit(status=2, message=f"report failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
