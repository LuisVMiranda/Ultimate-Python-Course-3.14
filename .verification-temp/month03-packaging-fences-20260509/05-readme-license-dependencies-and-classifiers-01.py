import tomllib


PYPROJECT_TEXT = """
[project]
name = "desk-audit-helper"
version = "0.1.0"
description = "Review fictional desk audit records for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
dependencies = []
classifiers = [
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.14",
]
"""


PRIVATE_MARKERS = ("token=", "password=", "C:\\\\Users\\\\", "/home/", "private-index")


def review_public_metadata(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    issues: list[str] = []

    for field in ("readme", "license", "requires-python"):
        value = str(project.get(field, ""))
        if not value.strip():
            issues.append(f"Missing project.{field}.")

    dependencies = project.get("dependencies", [])
    if not isinstance(dependencies, list):
        issues.append("project.dependencies should be a list.")
        dependencies = []

    searchable_values = [str(project.get("readme", "")), *[str(item) for item in dependencies]]
    for value in searchable_values:
        lowered = value.lower()
        if any(marker.lower() in lowered for marker in PRIVATE_MARKERS):
            issues.append("Metadata appears to include private path, token, or private index detail.")
            break

    return issues


print(review_public_metadata(PYPROJECT_TEXT) or ["metadata looks public-safe for this lesson"])
