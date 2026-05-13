from pathlib import Path
import json
import re


FENCE = "`" * 3
COMMAND_BLOCK_PATTERN = re.compile(rf"{FENCE}(?:console|powershell|bash)\n(?P<body>.*?){FENCE}", re.DOTALL)
PRIVATE_MARKERS = ("--extra-index-url", "token=", "password=", "C:\\Users\\", "/home/private")


def create_setup_readme(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Ledger Tools\n\n"
        "## Requirements\n\n"
        "- Python 3.14 or later.\n"
        "- A local CSV file that does not contain real customer data.\n\n"
        "## Installation\n\n"
        "Create a virtual environment, then install the local project during practice.\n\n"
        f"{FENCE}console\n"
        "python -m pip install -e .\n"
        f"{FENCE}\n\n"
        "## Quickstart\n\n"
        f"{FENCE}console\n"
        "ledger-tools review examples/sample-ledger.csv\n"
        f"{FENCE}\n\n"
        "Expected result: a short summary of rows, totals, and validation warnings.\n",
        encoding="utf-8",
    )


def extract_documented_commands(text: str) -> list[str]:
    commands: list[str] = []
    for match in COMMAND_BLOCK_PATTERN.finditer(text):
        for line in match.group("body").splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                commands.append(stripped)
    return commands


def review_setup_readme(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    commands = extract_documented_commands(text)
    risky_markers = [marker for marker in PRIVATE_MARKERS if marker.lower() in text.lower()]
    return {
        "command_count": len(commands),
        "has_install_command": any("pip install" in command for command in commands),
        "has_quickstart_command": any(command.startswith("ledger-tools ") for command in commands),
        "risky_markers": risky_markers,
        "ready_for_next_review": bool(commands) and not risky_markers,
    }


def main() -> None:
    readme_path = Path("generated/month07-setup-readme/README.md")
    create_setup_readme(readme_path)
    print(json.dumps(review_setup_readme(readme_path), indent=2))


if __name__ == "__main__":
    main()
