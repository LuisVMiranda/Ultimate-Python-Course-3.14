from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tomllib
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO


sys.dont_write_bytecode = True

PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "ticket-reporter"
version = "0.1.0"
description = "Fictional support-ticket reporting CLI for packaging practice."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"

[project.scripts]
ticket-report = "ticket_reporter.cli:main"
"""

TICKETS = (
    {"team": "billing", "open": 4, "priority": "high"},
    {"team": "platform", "open": 7, "priority": "high"},
    {"team": "support", "open": 2, "priority": "normal"},
)

PRIVATE_MARKERS = ("token=", "password=", "private-index", "c:\\\\users\\\\", "/home/")
OBJECT_REFERENCE_RE = re.compile(r"^(?P<module>[A-Za-z_][A-Za-z0-9_.]*):(?P<object>[A-Za-z_][A-Za-z0-9_]*)$")


@dataclass(frozen=True)
class ReviewResult:
    issues: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.issues


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-report",
        description="Report fictional support-ticket totals.",
        suggest_on_error=True,
        color=False,
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--minimum-open", type=int, default=1)
    return parser


def select_rows(minimum_open: int) -> list[dict[str, int | str]]:
    if minimum_open < 1:
        raise ValueError("minimum-open must be at least 1")
    return [ticket for ticket in TICKETS if int(ticket["open"]) >= minimum_open]


def render_rows(rows: list[dict[str, int | str]], report_format: str, stdout: TextIO) -> None:
    if report_format == "json":
        print(json.dumps(rows, sort_keys=True), file=stdout)
        return
    for row in rows:
        print(f"{row['team']}: {row['open']} open ({row['priority']})", file=stdout)


def run_cli(argv: list[str] | None = None, *, stdout: TextIO = sys.stdout, stderr: TextIO = sys.stderr) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = select_rows(args.minimum_open)
    except ValueError as error:
        print(f"error: {error}", file=stderr)
        return 2
    render_rows(rows, args.format, stdout)
    return 0


def create_cli_scaffold(root: Path) -> Path:
    project_root = root / "ticket-reporter"
    package_root = project_root / "src" / "ticket_reporter"
    package_root.mkdir(parents=True, exist_ok=True)
    (project_root / "pyproject.toml").write_text(PYPROJECT_TEXT.strip() + "\n", encoding="utf-8")
    (project_root / "README.md").write_text("# Ticket Reporter\n\nLocal CLI practice project.\n", encoding="utf-8")
    (project_root / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (package_root / "__init__.py").write_text('__version__ = "0.1.0"\n', encoding="utf-8")
    (package_root / "cli.py").write_text(
        "def main() -> int:\n"
        "    from ticket_reporter.runtime import run\n"
        "    return run()\n",
        encoding="utf-8",
    )
    (package_root / "runtime.py").write_text(
        "def run() -> int:\n"
        "    print('ticket reporter placeholder')\n"
        "    return 0\n",
        encoding="utf-8",
    )
    return project_root


def review_cli_scaffold(project_root: Path) -> ReviewResult:
    issues: list[str] = []
    pyproject_path = project_root / "pyproject.toml"
    if not pyproject_path.exists():
        return ReviewResult(("Missing pyproject.toml.",))

    text = pyproject_path.read_text(encoding="utf-8")
    lowered_text = text.lower()
    if any(marker in lowered_text for marker in PRIVATE_MARKERS):
        issues.append("Metadata contains private path, token, or private index marker.")

    data = tomllib.loads(text)
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    if not isinstance(scripts, dict) or "ticket-report" not in scripts:
        issues.append("Missing ticket-report script.")
        return ReviewResult(tuple(issues))

    target = str(scripts["ticket-report"])
    match = OBJECT_REFERENCE_RE.fullmatch(target)
    if match is None:
        issues.append("Script target must use package.module:function format.")
        return ReviewResult(tuple(issues))

    module_parts = match.group("module").split(".")
    module_path = project_root / "src" / Path(*module_parts).with_suffix(".py")
    package_init = project_root / "src" / module_parts[0] / "__init__.py"
    if not module_path.exists():
        issues.append(f"Missing script module: {module_path.as_posix()}")
    if not package_init.exists():
        issues.append("Missing package __init__.py marker.")
    if match.group("object") != "main":
        issues.append("CLI entry point should target main.")

    return ReviewResult(tuple(issues))


class CapstoneTests(unittest.TestCase):
    def test_cli_text_output_filters_rows(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = run_cli(["--minimum-open", "4"], stdout=stdout, stderr=stderr)
        self.assertEqual(exit_code, 0)
        self.assertIn("billing: 4 open", stdout.getvalue())
        self.assertNotIn("support", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_cli_json_output_is_parseable(self) -> None:
        stdout = io.StringIO()
        exit_code = run_cli(["--format", "json", "--minimum-open", "7"], stdout=stdout, stderr=io.StringIO())
        self.assertEqual(exit_code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed[0]["team"], "platform")

    def test_cli_rejects_invalid_minimum(self) -> None:
        stderr = io.StringIO()
        exit_code = run_cli(["--minimum-open", "0"], stdout=io.StringIO(), stderr=stderr)
        self.assertEqual(exit_code, 2)
        self.assertIn("minimum-open must be at least 1", stderr.getvalue())

    def test_scaffold_review_passes(self) -> None:
        project_root = create_cli_scaffold(Path("generated/month04-cli-capstone-tests"))
        result = review_cli_scaffold(project_root)
        self.assertTrue(result.passed, result.issues)

    def test_scaffold_review_catches_missing_script_module(self) -> None:
        project_root = create_cli_scaffold(Path("generated/month04-cli-capstone-missing-module"))
        (project_root / "src" / "ticket_reporter" / "cli.py").unlink()
        result = review_cli_scaffold(project_root)
        self.assertIn("Missing script module", " ".join(result.issues))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Review a local installable CLI scaffold.", color=False)
    parser.add_argument("--root", default="generated/month04-cli-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(CapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    project_root = create_cli_scaffold(Path(args.root))
    review = review_cli_scaffold(project_root)
    print("installable CLI scaffold: ready for local build lesson" if review.passed else "installable CLI scaffold: needs fixes")
    for issue in review.issues:
        print(f"- {issue}")
    return 0 if review.passed else 2


if __name__ == "__main__":
    raise SystemExit(main())