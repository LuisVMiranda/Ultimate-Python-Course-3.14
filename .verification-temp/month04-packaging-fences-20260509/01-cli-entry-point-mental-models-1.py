from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass


SAMPLE_PYPROJECT = """
[project]
name = "ticket-reporter"
version = "0.1.0"

[project.scripts]
ticket-report = "ticket_reporter.cli:main"
"""

COMMAND_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
OBJECT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*:[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True)
class ScriptMapping:
    command: str
    target: str

    @property
    def module_name(self) -> str:
        return self.target.split(":", 1)[0]

    @property
    def object_name(self) -> str:
        return self.target.split(":", 1)[1]


def read_script_mappings(text: str) -> list[ScriptMapping]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    scripts = project.get("scripts", {})
    if not isinstance(scripts, dict):
        return []
    return [ScriptMapping(command=str(name), target=str(target)) for name, target in scripts.items()]


def validate_mapping(mapping: ScriptMapping) -> list[str]:
    issues: list[str] = []
    if not COMMAND_RE.fullmatch(mapping.command):
        issues.append(f"Command name is not shell-friendly: {mapping.command}")
    if not OBJECT_RE.fullmatch(mapping.target):
        issues.append(f"Target must look like package.module:function: {mapping.target}")
    return issues


def explain_mapping(mapping: ScriptMapping) -> str:
    return (
        f"Install command '{mapping.command}' so it imports "
        f"'{mapping.module_name}' and calls '{mapping.object_name}()'."
    )


def main() -> None:
    for mapping in read_script_mappings(SAMPLE_PYPROJECT):
        print(explain_mapping(mapping))
        issues = validate_mapping(mapping)
        print("status: valid" if not issues else f"issues: {issues}")


if __name__ == "__main__":
    main()