from pathlib import Path
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"
dependencies = ["python-dateutil>=2.9"]

[project.optional-dependencies]
charts = ["matplotlib>=3.9"]
postgres = ["psycopg[binary]>=3.2"]
all = ["matplotlib>=3.9", "psycopg[binary]>=3.2"]
misc = []
"""

FEATURE_NOTES = {
    "charts": "Render fictional ledger summaries as local image files.",
    "postgres": "Connect to a controlled training database adapter.",
    "all": "Install every optional user-facing feature.",
}


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_optional_dependencies(path: Path) -> dict[str, list[str]]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    optional = project.get("optional-dependencies", {})
    if not isinstance(optional, dict):
        return {}
    return {
        name: values
        for name, values in optional.items()
        if isinstance(name, str) and isinstance(values, list)
    }


def review_extras(optional: dict[str, list[str]], feature_notes: dict[str, str]) -> list[str]:
    findings: list[str] = []

    for extra_name, dependencies in sorted(optional.items()):
        if extra_name not in feature_notes:
            findings.append(f"{extra_name}: missing feature note")
        if extra_name in {"misc", "other", "stuff"}:
            findings.append(f"{extra_name}: vague extra name")
        if not dependencies:
            findings.append(f"{extra_name}: empty dependency list")
        if any(not isinstance(item, str) or not item.strip() for item in dependencies):
            findings.append(f"{extra_name}: invalid dependency text")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-optional-dependencies/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    optional = read_optional_dependencies(pyproject_path)

    for finding in review_extras(optional, FEATURE_NOTES):
        print(finding)


if __name__ == "__main__":
    main()
