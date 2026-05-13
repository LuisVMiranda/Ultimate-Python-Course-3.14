from pathlib import Path
import re
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"

[dependency-groups]
test = ["pytest>=8", "coverage[toml]>=7"]
lint = ["ruff>=0.6"]
docs = ["sphinx>=8"]
quality = [{include-group = "test"}, {include-group = "lint"}]
"Quality" = ["mypy>=1.11"]
"""


def normalize_group_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_dependency_groups(path: Path) -> dict[str, list[object]]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    groups = data.get("dependency-groups", {})
    if not isinstance(groups, dict):
        return {}
    return {name: value for name, value in groups.items() if isinstance(name, str) and isinstance(value, list)}


def review_group_names(groups: dict[str, list[object]]) -> list[str]:
    findings: list[str] = []
    seen: dict[str, str] = {}

    for original_name in groups:
        normalized = normalize_group_name(original_name)
        previous = seen.get(normalized)
        if previous is not None:
            findings.append(f"{original_name}: duplicates normalized group name from {previous}")
        seen[normalized] = original_name

    return findings


def review_group_items(groups: dict[str, list[object]]) -> list[str]:
    findings: list[str] = []
    normalized_names = {normalize_group_name(name) for name in groups}

    for group_name, items in groups.items():
        for item in items:
            if isinstance(item, str):
                continue
            if isinstance(item, dict) and set(item) == {"include-group"}:
                included = normalize_group_name(str(item["include-group"]))
                if included not in normalized_names:
                    findings.append(f"{group_name}: includes missing group {item['include-group']}")
                continue
            findings.append(f"{group_name}: invalid group item {item!r}")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-dependency-groups/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    groups = read_dependency_groups(pyproject_path)
    findings = review_group_names(groups) + review_group_items(groups)

    for finding in findings:
        print(finding)


if __name__ == "__main__":
    main()
