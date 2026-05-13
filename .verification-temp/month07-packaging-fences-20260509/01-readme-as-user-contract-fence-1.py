from pathlib import Path
import json


REQUIRED_SECTIONS = (
    "# Ledger Tools",
    "## Purpose",
    "## Requirements",
    "## Installation",
    "## Quickstart",
    "## Support",
)


def create_demo_readme(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Ledger Tools\n\n"
        "## Purpose\n\n"
        "Review small fictional ledger exports before reconciliation.\n\n"
        "## Requirements\n\n"
        "- Python 3.14 or later.\n\n"
        "## Installation\n\n"
        "Use a virtual environment before installing local packages.\n\n"
        "## Quickstart\n\n"
        "Run the `ledger-tools review sample.csv` command after installation.\n\n"
        "## Support\n\n"
        "Open an issue with the command, expected result, and actual result.\n",
        encoding="utf-8",
    )


def check_required_sections(readme_path: Path) -> dict[str, object]:
    text = readme_path.read_text(encoding="utf-8")
    missing = [section for section in REQUIRED_SECTIONS if section not in text]
    return {
        "file": str(readme_path),
        "missing_sections": missing,
        "ready_for_next_review": not missing,
    }


def main() -> None:
    readme_path = Path("generated/month07-readme-contract/README.md")
    create_demo_readme(readme_path)
    report = check_required_sections(readme_path)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
