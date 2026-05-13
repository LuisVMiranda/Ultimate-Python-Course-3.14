import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "fictional-report-tools"
version = "0.1.0"
requires-python = ">=3.14"
"""


def validate_build_system(text: str) -> list[str]:
    data = tomllib.loads(text)
    build_system = data.get("build-system")
    issues: list[str] = []

    if not isinstance(build_system, dict):
        return ["Missing [build-system] table."]

    requires = build_system.get("requires")
    backend = build_system.get("build-backend")

    if not isinstance(requires, list) or not requires:
        issues.append("build-system.requires must be a non-empty list.")
    elif not all(isinstance(item, str) and item.strip() for item in requires):
        issues.append("Every build requirement must be a non-empty string.")

    if not isinstance(backend, str) or not backend.strip():
        issues.append("build-system.build-backend must be a non-empty string.")

    return issues


problems = validate_build_system(PYPROJECT_TEXT)
print("ready" if not problems else problems)
