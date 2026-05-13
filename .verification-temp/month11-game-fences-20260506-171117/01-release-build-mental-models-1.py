from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseProject:
    name: str
    entry_point: str
    required_files: tuple[str, ...]
    excluded_files: tuple[str, ...]


def validate_release_plan(project: ReleaseProject) -> list[str]:
    issues: list[str] = []
    if not project.name.strip():
        issues.append("missing project name")
    if ":" not in project.entry_point:
        issues.append("entry point should look like package.module:function")
    if not project.required_files:
        issues.append("no required files declared")
    for filename in project.excluded_files:
        if filename.endswith((".env", ".sqlite", ".log")):
            continue
        issues.append(f"review excluded file name: {filename}")
    return issues


def main() -> None:
    plan = ReleaseProject(
        name="Star Orchard",
        entry_point="star_orchard.__main__:main",
        required_files=("pyproject.toml", "src/star_orchard/__main__.py", "assets/levels/level01.json"),
        excluded_files=(".env", "debug.log"),
    )
    issues = validate_release_plan(plan)
    print("release plan ready" if not issues else issues)


if __name__ == "__main__":
    main()
