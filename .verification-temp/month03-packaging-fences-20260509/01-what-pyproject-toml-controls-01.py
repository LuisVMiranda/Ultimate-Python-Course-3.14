import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
description = "Summarize fictional support tickets for training."
readme = "README.md"
requires-python = ">=3.14"
"""


def summarize_pyproject(text: str) -> list[str]:
    data = tomllib.loads(text)
    build = data.get("build-system", {})
    project = data.get("project", {})

    return [
        f"distribution name: {project.get('name', '<missing>')}",
        f"version: {project.get('version', '<missing>')}",
        f"python support: {project.get('requires-python', '<missing>')}",
        f"build backend: {build.get('build-backend', '<missing>')}",
    ]


for line in summarize_pyproject(PYPROJECT_TEXT):
    print(line)
