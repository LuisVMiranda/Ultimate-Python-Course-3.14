import tomllib
from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectMetadata:
    name: str
    version: str
    requires_python: str
    scripts: tuple[str, ...]


def read_project_metadata(toml_text: str) -> ProjectMetadata:
    data = tomllib.loads(toml_text)
    project = data.get("project", {})
    scripts = data.get("project", {}).get("scripts", {})
    return ProjectMetadata(
        name=str(project.get("name", "")).strip(),
        version=str(project.get("version", "")).strip(),
        requires_python=str(project.get("requires-python", "")).strip(),
        scripts=tuple(sorted(scripts)),
    )


def metadata_issues(metadata: ProjectMetadata) -> list[str]:
    issues: list[str] = []
    if not metadata.name:
        issues.append("missing project.name")
    if not metadata.version:
        issues.append("missing project.version")
    if "3.14" not in metadata.requires_python:
        issues.append("requires-python should mention Python 3.14 for this course")
    if not metadata.scripts:
        issues.append("no player launch script declared")
    return issues


def main() -> None:
    sample = """
[project]
name = "star-orchard"
version = "0.1.0"
requires-python = ">=3.14"

[project.scripts]
star-orchard = "star_orchard.__main__:main"
"""
    metadata = read_project_metadata(sample)
    print(metadata)
    print(metadata_issues(metadata))


if __name__ == "__main__":
    main()
