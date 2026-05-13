from pathlib import Path
import tomllib


def load_toml(path: Path) -> dict:
    with path.open("rb") as file:
        return tomllib.load(file)


def review_build_system(project_root: Path) -> list[str]:
    pyproject = project_root / "pyproject.toml"
    if not pyproject.exists():
        return ["Missing pyproject.toml"]

    data = load_toml(pyproject)
    build_system = data.get("build-system", {})
    messages: list[str] = []

    requires = build_system.get("requires")
    backend = build_system.get("build-backend")

    if not isinstance(requires, list) or not requires:
        messages.append("Missing build-system.requires list")

    if not isinstance(backend, str) or not backend.strip():
        messages.append("Missing build-system.build-backend")

    return messages or ["Build-system table is ready for a local build"]


def write_demo_project(root: Path) -> Path:
    project = root / "generated" / "month05-build-review"
    project.mkdir(parents=True, exist_ok=True)
    (project / "pyproject.toml").write_text(
        "\n".join(
            [
                "[build-system]",
                'requires = ["setuptools>=77"]',
                'build-backend = "setuptools.build_meta"',
                "",
                "[project]",
                'name = "release-reviewer-demo"',
                'version = "0.1.0"',
            ]
        ),
        encoding="utf-8",
    )
    return project


if __name__ == "__main__":
    demo = write_demo_project(Path.cwd())
    for message in review_build_system(demo):
        print(message)