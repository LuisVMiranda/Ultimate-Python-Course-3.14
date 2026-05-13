from pathlib import Path
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"
dependencies = [
  "httpx>=0.27",
  "rich",
  "legacy-helper==1.2.0",
]
"""


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_project(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8")).get("project", {})


def review_runtime_dependencies(project: dict) -> list[str]:
    findings: list[str] = []
    requires_python = project.get("requires-python")
    dependencies = project.get("dependencies", [])

    if not isinstance(requires_python, str) or not requires_python.strip():
        findings.append("missing requires-python")

    if not isinstance(dependencies, list):
        findings.append("dependencies must be a list")
        return findings

    for dependency in dependencies:
        if not isinstance(dependency, str):
            findings.append("dependency entry is not text")
            continue
        if "==" in dependency:
            findings.append(f"{dependency}: exact runtime pin needs justification")
        elif not any(operator in dependency for operator in (">=", "~=", ">", "<", "!=")):
            findings.append(f"{dependency}: no visible version bound")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-runtime-dependencies/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    project = read_project(pyproject_path)

    findings = review_runtime_dependencies(project)
    for finding in findings:
        print(finding)


if __name__ == "__main__":
    main()
