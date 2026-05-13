from pathlib import Path
import json


REQUIRED_SECTIONS = (
    "# ",
    "## Project Summary",
    "## Features",
    "## Prerequisites",
    "## Setup",
    "## Usage",
    "## Evidence",
    "## Limitations",
    "## Privacy Notes",
)
BLOCKED_TERMS = ("password", "secret", "token", ".env", "production ready", "guaranteed")


def check_sections(markdown: str) -> list[str]:
    return [section for section in REQUIRED_SECTIONS if section not in markdown]


def check_blocked_terms(markdown: str) -> list[str]:
    lowered = markdown.lower()
    return [term for term in BLOCKED_TERMS if term in lowered]


def review_readme(markdown: str) -> dict[str, object]:
    missing_sections = check_sections(markdown)
    blocked_terms = check_blocked_terms(markdown)
    return {
        "missing_sections": missing_sections,
        "blocked_terms": blocked_terms,
        "ready_for_human_review": not missing_sections and not blocked_terms,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


sample_readme = """# Study Ledger

## Project Summary

Study Ledger helps Python learners keep public learning evidence clear.

## Features

- Generates a Markdown learning log.

## Prerequisites

- Python 3.14

## Setup

Create a local generated folder.

## Usage

Run the script from the project root.

## Evidence

- Includes deterministic validation checks.

## Limitations

- Local-only practice project.

## Privacy Notes

- Use fictional data only.
"""

report = review_readme(sample_readme)
write_report(Path("generated/month02-readme-quality/readme-review.json"), report)
print(report["ready_for_human_review"])
