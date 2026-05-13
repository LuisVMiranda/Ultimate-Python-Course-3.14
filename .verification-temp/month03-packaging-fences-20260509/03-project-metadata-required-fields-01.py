import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "desk-audit-helper"
version = "0.1.0"
description = "Check fictional desk audit records for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
"""


REQUIRED_PROJECT_FIELDS = [
    "name",
    "version",
    "description",
    "readme",
    "requires-python",
]


def validate_project_fields(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    issues: list[str] = []
    dynamic_fields = set(project.get("dynamic", []))

    for field in REQUIRED_PROJECT_FIELDS:
        has_static_value = bool(project.get(field))
        is_dynamic = field in dynamic_fields
        if not has_static_value and not is_dynamic:
            issues.append(f"Missing project.{field}.")

    if "name" in dynamic_fields:
        issues.append("project.name must be static, not dynamic.")

    return issues


for issue in validate_project_fields(PYPROJECT_TEXT):
    print(issue)
print("metadata review complete")
