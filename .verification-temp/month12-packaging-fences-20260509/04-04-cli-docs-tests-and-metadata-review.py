import re
import tomllib


PYPROJECT = """
[project]
name = "ticket-notes"
version = "0.1.0"
requires-python = ">=3.14"

[project.scripts]
ticket-notes = "ticket_notes.cli:main"
"""

README = """
# Ticket Notes

Format support-ticket notes before review.

Usage:

    ticket-notes --title "slow checkout" --priority high
"""

TEST_NAMES = {
    "test_clean_title_strips_extra_spaces",
    "test_format_ticket_rejects_empty_title",
    "test_cli_contract_reports_priority",
}


def declared_script_names(pyproject_text: str) -> set[str]:
    data = tomllib.loads(pyproject_text)
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    return {str(name) for name in scripts}


def documented_commands(readme_text: str) -> set[str]:
    matches = re.findall(r"^\s{4}([a-z][a-z0-9-]+)\b", readme_text, flags=re.MULTILINE)
    return set(matches)


def review_cli_docs_tests(pyproject_text: str, readme_text: str, test_names: set[str]) -> list[str]:
    blockers: list[str] = []
    scripts = declared_script_names(pyproject_text)
    commands = documented_commands(readme_text)
    if not scripts:
        blockers.append("No CLI script is declared in metadata")
    if commands - scripts:
        blockers.append("README documents commands not declared in metadata")
    if scripts - commands:
        blockers.append("Declared CLI script is missing from README usage")
    if not any("cli" in name for name in test_names):
        blockers.append("No test name describes CLI behavior")
    return blockers


print(review_cli_docs_tests(PYPROJECT, README, TEST_NAMES))
