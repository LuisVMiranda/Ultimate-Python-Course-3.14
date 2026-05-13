from dataclasses import dataclass
import re
import tomllib


PYPROJECT = """
[build-system]
requires = ["example-backend==1.0.0"]
build-backend = "example_backend.build"

[project]
name = "ticket-notes"
version = "0.1.0"
description = "Format support-ticket notes for review."
requires-python = ">=3.14"
dependencies = []

[project.scripts]
ticket-notes = "ticket_notes.cli:main"
"""


@dataclass(frozen=True)
class LayoutReview:
    distribution_name: str
    import_package: str
    script_target: str
    blockers: tuple[str, ...]


def distribution_to_import_name(name: str) -> str:
    return name.replace("-", "_")


def valid_entry_point_target(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z_][\w.]*:[A-Za-z_]\w*", value))


def review_layout(pyproject_text: str, file_paths: set[str]) -> LayoutReview:
    data = tomllib.loads(pyproject_text)
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    name = str(project.get("name", ""))
    import_package = distribution_to_import_name(name)
    script_target = str(scripts.get(name, ""))

    blockers: list[str] = []
    if f"src/{import_package}/__init__.py" not in file_paths:
        blockers.append("Import package is missing from src layout")
    if f"src/{import_package}/cli.py" not in file_paths:
        blockers.append("CLI module is missing")
    if not valid_entry_point_target(script_target):
        blockers.append("Script entry point target is invalid")
    if not str(project.get("requires-python", "")).startswith(">=3.14"):
        blockers.append("Python requirement does not match course baseline")

    return LayoutReview(name, import_package, script_target, tuple(blockers))


paths = {"src/ticket_notes/__init__.py", "src/ticket_notes/cli.py", "tests/test_cli.py"}
print(review_layout(PYPROJECT, paths))
