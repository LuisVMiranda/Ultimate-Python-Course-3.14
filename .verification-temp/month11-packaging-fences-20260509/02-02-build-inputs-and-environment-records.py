from pathlib import Path
import json
import platform
import sys
import sysconfig
import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["example-backend==1.0.0"]
build-backend = "example_backend.build"

[project]
name = "ticket-notes"
version = "0.9.0"
requires-python = ">=3.14"
dependencies = []
"""


def write_demo_project(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(PYPROJECT_TEXT.strip() + "\n", encoding="utf-8")


def load_pyproject(root: Path) -> dict[str, object]:
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def text_or_unknown(value: object) -> str:
    return value if isinstance(value, str) and value.strip() else "unknown"


def build_environment_record(root: Path) -> dict[str, object]:
    data = load_pyproject(root)
    project = data.get("project", {})
    build_system = data.get("build-system", {})
    project_data = project if isinstance(project, dict) else {}
    build_data = build_system if isinstance(build_system, dict) else {}

    return {
        "project_name": text_or_unknown(project_data.get("name")),
        "project_version": text_or_unknown(project_data.get("version")),
        "requires_python": text_or_unknown(project_data.get("requires-python")),
        "build_backend": text_or_unknown(build_data.get("build-backend")),
        "build_requires": build_data.get("requires", []),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "python_cache_tag": sys.implementation.cache_tag,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "system": platform.system(),
        "stdlib": sysconfig.get_path("stdlib"),
        "timestamp_policy": "fixed in release automation before real builds",
        "package_index_contacted": False,
        "credential_material_recorded": False,
        "private_paths_recorded": False,
    }


def main() -> None:
    root = Path("generated/month11-environment-records/project")
    report = Path("generated/month11-environment-records/environment-record.json")
    write_demo_project(root)
    record = build_environment_record(root)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"Wrote {report}")


if __name__ == "__main__":
    main()