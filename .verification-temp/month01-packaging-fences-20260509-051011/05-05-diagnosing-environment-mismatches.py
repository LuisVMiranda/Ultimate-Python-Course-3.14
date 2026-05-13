from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def diagnose_environment() -> dict[str, str | bool]:
    in_venv = sys.prefix != sys.base_prefix
    pip_available = importlib.util.find_spec("pip") is not None
    return {
        "python_version": sys.version.split()[0],
        "python_executable": sys.executable,
        "in_virtual_environment": in_venv,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "pip_importable": pip_available,
        "current_folder": str(Path.cwd()),
    }


def recommendation(report: dict[str, str | bool]) -> str:
    if not report["in_virtual_environment"]:
        return "Create or activate .venv, then rerun this diagnostic."
    if not report["pip_importable"]:
        return "Recreate .venv or bootstrap pip using documented setup steps."
    return "Environment evidence looks consistent; debug the project-specific error next."


def main() -> None:
    report = diagnose_environment()
    for key, value in report.items():
        print(f"{key}: {value}")
    print(f"next_step: {recommendation(report)}")


if __name__ == "__main__":
    main()
