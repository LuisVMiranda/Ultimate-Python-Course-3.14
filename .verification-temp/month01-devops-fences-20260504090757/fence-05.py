from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD")


@dataclass(frozen=True)
class DiagnosticReport:
    python_version: str
    executable_name: str
    platform_name: str
    working_directory: str
    virtual_environment_active: bool
    environment: dict[str, str]


def redact(name: str, value: str | None) -> str:
    if value is None:
        return "<missing>"
    if any(word in name.upper() for word in SENSITIVE_WORDS):
        return "<redacted>"
    return value[:60]


def build_report(variable_names: tuple[str, ...]) -> DiagnosticReport:
    environment = {name: redact(name, os.environ.get(name)) for name in variable_names}
    return DiagnosticReport(
        python_version=platform.python_version(),
        executable_name=Path(sys.executable).name,
        platform_name=platform.system() or "unknown",
        working_directory=Path.cwd().name or str(Path.cwd()),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        environment=environment,
    )


def format_text(report: DiagnosticReport) -> str:
    lines = [
        f"Python: {report.python_version}",
        f"Executable: {report.executable_name}",
        f"Platform: {report.platform_name}",
        f"Working directory: {report.working_directory}",
        f"Virtual environment active: {report.virtual_environment_active}",
    ]
    for name, value in sorted(report.environment.items()):
        lines.append(f"Env {name}: {value}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a safe environment diagnostic report.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--env", action="append", default=[], help="Environment variable name to inspect.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = build_report(tuple(args.env))
    if args.format == "json":
        print(json.dumps(asdict(report), indent=2, sort_keys=True))
    else:
        print(format_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
