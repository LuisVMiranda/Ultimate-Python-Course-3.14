from __future__ import annotations

import argparse
import io
import json
import sys
import unittest
from typing import TextIO


TICKETS = (
    {"team": "billing", "open": 4},
    {"team": "platform", "open": 7},
    {"team": "support", "open": 2},
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ticket-report", color=False)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=3)
    return parser


def select_rows(limit: int) -> list[dict[str, int | str]]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    return list(TICKETS[:limit])


def write_report(rows: list[dict[str, int | str]], report_format: str, stdout: TextIO) -> None:
    if report_format == "json":
        print(json.dumps(rows, sort_keys=True), file=stdout)
        return
    for row in rows:
        print(f"{row['team']}: {row['open']} open", file=stdout)


def run(argv: list[str] | None = None, *, stdout: TextIO = sys.stdout, stderr: TextIO = sys.stderr) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = select_rows(args.limit)
    except ValueError as error:
        print(f"error: {error}", file=stderr)
        return 2
    write_report(rows, args.format, stdout)
    return 0


class CliTests(unittest.TestCase):
    def test_text_output_uses_limit(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = run(["--limit", "2"], stdout=stdout, stderr=stderr)
        self.assertEqual(exit_code, 0)
        self.assertIn("billing: 4 open", stdout.getvalue())
        self.assertNotIn("support", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_json_output_is_machine_readable(self) -> None:
        stdout = io.StringIO()
        exit_code = run(["--format", "json", "--limit", "1"], stdout=stdout, stderr=io.StringIO())
        self.assertEqual(exit_code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed[0]["team"], "billing")

    def test_invalid_limit_returns_validation_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = run(["--limit", "0"], stdout=stdout, stderr=stderr)
        self.assertEqual(exit_code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("limit must be at least 1", stderr.getvalue())


if __name__ == "__main__":
    raise SystemExit(unittest.main())