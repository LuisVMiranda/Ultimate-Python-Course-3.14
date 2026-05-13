from __future__ import annotations

import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "deskcheck"
version = "0.1.0"
description = "A small package-ready desktop checklist utility"
requires-python = ">=3.14"
dependencies = []

[project.gui-scripts]
deskcheck = "deskcheck.app:main"
"""


def load_project_metadata(text: str) -> dict[str, object]:
    return tomllib.loads(text)


def validate_desktop_pyproject(metadata: dict[str, object]) -> list[str]:
    errors: list[str] = []
    project = metadata.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    for required_key in ("name", "version", "requires-python"):
        if not project.get(required_key):
            errors.append(f"Missing project.{required_key}.")

    gui_scripts = project.get("gui-scripts")
    if not isinstance(gui_scripts, dict) or not gui_scripts:
        errors.append("Add [project.gui-scripts] for the desktop launcher.")

    dependencies = project.get("dependencies", [])
    if not isinstance(dependencies, list):
        errors.append("project.dependencies must be a list.")

    requires_python = str(project.get("requires-python", ""))
    if "3.14" not in requires_python:
        errors.append("This lesson expects Python 3.14 support to be declared.")

    return errors


def main() -> None:
    metadata = load_project_metadata(PYPROJECT_TEXT)
    errors = validate_desktop_pyproject(metadata)
    if errors:
        print("Packaging metadata needs work:")
        for error in errors:
            print(f"- {error}")
    else:
        project = metadata["project"]
        print(f"{project['name']} {project['version']} metadata looks ready.")


if __name__ == "__main__":
    main()