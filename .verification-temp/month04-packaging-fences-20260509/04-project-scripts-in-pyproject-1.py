from __future__ import annotations

import re
import tomllib
from pathlib import Path


SAMPLE_PYPROJECT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "ticket-reporter"
version = "0.1.0"
requires-python = ">=3.14"

[project.scripts]
ticket-report = "ticket_reporter.cli:main"
"""

OBJECT_REFERENCE_RE = re.compile(r"^(?P<module>[A-Za-z_][A-Za-z0-9_.]*):(?P<object>[A-Za-z_][A-Za-z0-9_]*)$")


def write_sample_project(root: Path) -> Path:
    project_root = root / "ticket-reporter"
    package_root = project_root / "src" / "ticket_reporter"
    package_root.mkdir(parents=True, exist_ok=True)
    (project_root / "pyproject.toml").write_text(SAMPLE_PYPROJECT.strip() + "\n", encoding="utf-8")
    (package_root / "__init__.py").write_text('__version__ = "0.1.0"\n', encoding="utf-8")
    (package_root / "cli.py").write_text("def main() -> int:\n    return 0\n", encoding="utf-8")
    return project_root


def review_scripts(project_root: Path) -> list[str]:
    issues: list[str] = []
    with (project_root / "pyproject.toml").open("rb") as file:
        data = tomllib.load(file)

    project = data.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    scripts = project.get("scripts")
    if not isinstance(scripts, dict) or not scripts:
        return ["Missing [project.scripts] table."]

    entry_points = project.get("entry-points", {})
    if isinstance(entry_points, dict) and "console_scripts" in entry_points:
        issues.append("Use [project.scripts], not project.entry-points.console_scripts.")

    for command, target in scripts.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", str(command)):
            issues.append(f"Command name is not shell-friendly: {command}")
            continue

        match = OBJECT_REFERENCE_RE.fullmatch(str(target))
        if match is None:
            issues.append(f"Invalid script target for {command}: {target}")
            continue

        module_path = Path("src", *match.group("module").split(".")).with_suffix(".py")
        package_init = project_root / "src" / match.group("module").split(".")[0] / "__init__.py"
        if not (project_root / module_path).exists():
            issues.append(f"Missing module file for {command}: {module_path.as_posix()}")
        if not package_init.exists():
            issues.append(f"Missing package marker for {command}: {package_init.as_posix()}")

    return issues


def main() -> None:
    project_root = write_sample_project(Path("generated/month04-project-scripts"))
    issues = review_scripts(project_root)
    print("scripts: ok" if not issues else "scripts: needs fixes")
    for issue in issues:
        print(f"- {issue}")


if __name__ == "__main__":
    main()