from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeclaredDependency:
    name: str
    raw: str
    source: str
    group: str


def normalize_name(raw_name: str) -> str:
    return raw_name.strip().lower().replace("_", "-")


def dependency_name(requirement: str) -> str:
    cleaned = requirement.strip()
    if " @ " in cleaned:
        cleaned = cleaned.split(" @ ", 1)[0]
    for marker in ["==", "~=", ">=", "<=", "!=", ">", "<", ";", "["]:
        if marker in cleaned:
            cleaned = cleaned.split(marker, 1)[0]
    return normalize_name(cleaned)


def parse_requirements_text(text: str, source: str) -> list[DeclaredDependency]:
    dependencies: list[DeclaredDependency] = []
    for line in text.splitlines():
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        if cleaned.startswith("-"):
            dependencies.append(DeclaredDependency("tool-option", cleaned, source, "requirements-option"))
            continue
        dependencies.append(DeclaredDependency(dependency_name(cleaned), cleaned, source, "runtime"))
    return dependencies


def parse_pyproject_text(text: str, source: str) -> list[DeclaredDependency]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    dependencies: list[DeclaredDependency] = []

    for requirement in project.get("dependencies", []):
        dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, "project.dependencies"))

    optional = project.get("optional-dependencies", {})
    if isinstance(optional, dict):
        for group, requirements in optional.items():
            for requirement in requirements:
                dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, f"optional.{group}"))

    build_system = data.get("build-system", {})
    for requirement in build_system.get("requires", []):
        dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, "build-system.requires"))

    return dependencies


workspace = Path(".verification-temp/cyber-month05-metadata")
workspace.mkdir(parents=True, exist_ok=True)
(workspace / "requirements.txt").write_text("requests==2.32.0\npytest>=8\n", encoding="utf-8")
(workspace / "pyproject.toml").write_text(
    """
[build-system]
requires = ["setuptools>=70"]

[project]
name = "training-app"
dependencies = ["httpx>=0.27", "rich==13.7.1"]

[project.optional-dependencies]
test = ["pytest>=8"]
""".strip(),
    encoding="utf-8",
)

found = []
found.extend(parse_requirements_text((workspace / "requirements.txt").read_text(encoding="utf-8"), "requirements.txt"))
found.extend(parse_pyproject_text((workspace / "pyproject.toml").read_text(encoding="utf-8"), "pyproject.toml"))

for dependency in found:
    print(dependency)