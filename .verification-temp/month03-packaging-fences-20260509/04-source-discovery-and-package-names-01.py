import re
import tomllib
from pathlib import PurePosixPath


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
requires-python = ">=3.14"

[tool.setuptools.packages.find]
where = ["src"]
"""


def distribution_to_import_guess(distribution_name: str) -> str:
    lowered = distribution_name.lower()
    return re.sub(r"[-.]+", "_", lowered)


def review_source_discovery(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    package_name = str(project.get("name", ""))
    expected_import = distribution_to_import_guess(package_name)
    find_config = data.get("tool", {}).get("setuptools", {}).get("packages", {}).get("find", {})
    where = find_config.get("where", [])

    issues: list[str] = []
    if not package_name:
        issues.append("Missing project.name.")
    if where != ["src"]:
        issues.append("Expected package discovery to look in src for this lesson.")

    expected_path = PurePosixPath("src") / expected_import / "__init__.py"
    print(f"expected import package marker: {expected_path}")
    return issues


print(review_source_discovery(PYPROJECT_TEXT))
