from pathlib import Path
import json


USEFUL_SUPPORT_PHRASES = (
    "python version",
    "command",
    "expected result",
    "actual result",
    "minimal sample",
)
UNSAFE_SUPPORT_PHRASES = (
    "paste your token",
    "upload real customer data",
    "share your .env",
    "send your password",
)


def create_support_readme(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Ledger Tools\n\n"
        "## Troubleshooting\n\n"
        "- Confirm your Python version is 3.14 or later.\n"
        "- Run the command again with a minimal sample CSV.\n"
        "- Compare the expected result with the actual result.\n\n"
        "## Support\n\n"
        "When opening an issue, include the command, Python version, expected result, "
        "actual result, and a minimal sample that contains no real customer data.\n",
        encoding="utf-8",
    )


def review_support_text(readme_path: Path) -> dict[str, object]:
    text = readme_path.read_text(encoding="utf-8").lower()
    present_useful = [phrase for phrase in USEFUL_SUPPORT_PHRASES if phrase in text]
    present_unsafe = [phrase for phrase in UNSAFE_SUPPORT_PHRASES if phrase in text]
    return {
        "useful_evidence_count": len(present_useful),
        "missing_evidence_phrases": sorted(set(USEFUL_SUPPORT_PHRASES) - set(present_useful)),
        "unsafe_phrases": present_unsafe,
        "ready_for_support_review": len(present_useful) >= 4 and not present_unsafe,
    }


def main() -> None:
    readme_path = Path("generated/month07-support-boundaries/README.md")
    create_support_readme(readme_path)
    print(json.dumps(review_support_text(readme_path), indent=2))


if __name__ == "__main__":
    main()
