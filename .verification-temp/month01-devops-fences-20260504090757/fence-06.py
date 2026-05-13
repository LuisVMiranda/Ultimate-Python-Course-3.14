from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD", "CREDENTIAL")
MAX_OUTPUT = 160


@dataclass(frozen=True)
class ProcessResult:
    name: str
    status: str
    return_code: int | None
    output_preview: str


@dataclass(frozen=True)
class DiagnosticReport:
    python_version: str
    executable_name: str
    implementation: str
    platform_name: str
    working_directory: str
    virtual_environment_active: bool
    environment: dict[str, str]
    process_checks: list[ProcessResult]


Runner = Callable[[list[str], float], subprocess.CompletedProcess[str]]


def redact(name: str, value: str | None) -> str:
    if value is None:
        return "<missing>"
    if any(word in name.upper() for word in SENSITIVE_WORDS):
        return "<redacted>"
    if name.upper() == "PATH":
        return "<present>"
    return value[:60]


def preview(text: str, limit: int = MAX_OUTPUT) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[:limit] + "...<truncated>"


def default_runner(command: list[str], timeout_seconds: float) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
    )


def run_python_check(runner: Runner = default_runner, timeout_seconds: float = 3.0) -> ProcessResult:
    try:
        completed = runner([sys.executable, "--version"], timeout_seconds)
    except subprocess.TimeoutExpired:
        return ProcessResult("python-version", "timeout", None, "<timed out>")

    output = completed.stdout or completed.stderr
    return ProcessResult(
        name="python-version",
        status="ok" if completed.returncode == 0 else "failed",
        return_code=completed.returncode,
        output_preview=preview(output),
    )


def build_report(
    variable_names: tuple[str, ...],
    include_process_check: bool,
    runner: Runner = default_runner,
) -> DiagnosticReport:
    environment = {name: redact(name, os.environ.get(name)) for name in variable_names}
    checks = [run_python_check(runner)] if include_process_check else []
    return DiagnosticReport(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        implementation=platform.python_implementation(),
        platform_name=platform.system() or "unknown",
        working_directory=Path.cwd().name or str(Path.cwd()),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        environment=environment,
        process_checks=checks,
    )


def format_text(report: DiagnosticReport) -> str:
    lines = [
        f"Python: {report.python_version}",
        f"Executable: {report.executable_name}",
        f"Implementation: {report.implementation}",
        f"Platform: {report.platform_name}",
        f"Working directory: {report.working_directory}",
        f"Virtual environment active: {report.virtual_environment_active}",
    ]
    for name, value in sorted(report.environment.items()):
        lines.append(f"Env {name}: {value}")
    for check in report.process_checks:
        lines.append(
            f"Check {check.name}: {check.status} "
            f"return_code={check.return_code} output={check.output_preview}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a safe DevOps environment diagnostic report.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--env", action="append", default=[], help="Environment variable name to inspect.")
    parser.add_argument("--run-process-check", action="store_true", help="Run the allowlisted Python version check.")
    parser.add_argument("--self-test", action="store_true", help="Run the built-in capstone tests.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(DiagnosticCliTests)
        )
        return 0 if result.wasSuccessful() else 1

    report = build_report(tuple(args.env), args.run_process_check)
    if args.format == "json":
        print(json.dumps(asdict(report), indent=2, sort_keys=True))
    else:
        print(format_text(report))
    return 0


class DiagnosticCliTests(unittest.TestCase):
    def test_redacts_secret_like_names(self) -> None:
        self.assertEqual(redact("API_TOKEN", "abc123"), "<redacted>")

    def test_reports_missing_environment_variable(self) -> None:
        self.assertEqual(redact("NOT_DEFINED_EXAMPLE", None), "<missing>")

    def test_preview_truncates_long_output(self) -> None:
        self.assertIn("<truncated>", preview("x" * 300, limit=20))

    def test_process_check_classifies_success(self) -> None:
        def fake_runner(command: list[str], timeout_seconds: float) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(command, 0, stdout="Python 3.14.4\n", stderr="")

        result = run_python_check(fake_runner)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.return_code, 0)

    def test_report_includes_requested_environment_names(self) -> None:
        report = build_report(("MISSING_FOR_TEST",), include_process_check=False)
        self.assertEqual(report.environment["MISSING_FOR_TEST"], "<missing>")
        self.assertEqual(report.process_checks, [])


if __name__ == "__main__":
    raise SystemExit(main())
