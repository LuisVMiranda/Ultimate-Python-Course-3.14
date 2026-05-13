from pathlib import Path
import json
import re
import tomllib


FENCE = "`" * 3
COMMAND_BLOCK_PATTERN = re.compile(rf"{FENCE}console\n(?P<body>.*?){FENCE}", re.DOTALL)


def create_demo_project(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.7.0'\n\n"
        "[project.scripts]\n"
        "ledger-tools = 'ledger_tools.cli:main'\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        "# Ledger Tools\n\n"
        "## Quickstart\n\n"
        f"{FENCE}console\n"
        "ledger-tools review examples/sample-ledger.csv\n"
        f"{FENCE}\n",
        encoding="utf-8",
    )


def read_script_names(pyproject_path: Path) -> set[str]:
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    scripts = data.get("project", {}).get("scripts", {})
    if not isinstance(scripts, dict):
        return set()
    return {name for name in scripts if isinstance(name, str)}


def read_documented_command_names(readme_path: Path) -> set[str]:
    text = readme_path.read_text(encoding="utf-8")
    names: set[str] = set()
    for match in COMMAND_BLOCK_PATTERN.finditer(text):
        for line in match.group("body").splitlines():
            parts = line.strip().split()
            if parts:
                names.add(parts[0])
    return names


def compare_readme_to_scripts(root: Path) -> dict[str, object]:
    script_names = read_script_names(root / "pyproject.toml")
    documented_names = read_documented_command_names(root / "README.md")
    return {
        "script_names": sorted(script_names),
        "documented_names": sorted(documented_names),
        "undocumented_scripts": sorted(script_names - documented_names),
        "unknown_documented_commands": sorted(documented_names - script_names),
        "ready_for_example_review": documented_names <= script_names and bool(documented_names),
    }


def main() -> None:
    root = Path("generated/month07-example-match")
    create_demo_project(root)
    print(json.dumps(compare_readme_to_scripts(root), indent=2))


if __name__ == "__main__":
    main()
