# CLI Docs Tests And Metadata Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Connect CLI behavior, README examples, tests, and metadata.
- Review a fictional command contract without running shell commands.
- Detect mismatches between documented usage and declared scripts.
- Explain why tests should support the package's public promise.

## 🧠 Layman Explanation

A package portfolio should tell one consistent story. If the metadata declares a command named `ticket-notes`, the README should show that command, the tests should cover the behavior behind it, and the CLI module should expose a clear callable entry point.

> Key mental model: package polish means the command, docs, tests, and metadata agree.

This review stays inside Python data and text. It does not create command wrappers, execute shell commands, or install the package.

## 🌍 Why This Matters

Many package projects fail at the edges. The function works, but the README shows an old command. The CLI exists, but tests only cover helper functions. Metadata declares Python support, but docs never mention what version the package expects.

Reviewing these surfaces together teaches learners to think like maintainers. Users experience packages through names, commands, docs, and errors, not through internal intentions.

## 📚 Concept Walkthrough

| Surface | Evidence | Common Mismatch |
|---|---|---|
| CLI contract | Callable name and expected arguments | Entry point points to the wrong function |
| README | Usage and examples | Shows a command not declared in metadata |
| Tests | Behavior checks | Tests helpers but not user-visible behavior |
| Metadata | Name, version, scripts, Python requirement | Missing or outdated script table |
| Review note | Known limits | Claims complete safety from local checks |

## 💻 Code Example

This example compares metadata, docs, and tests for a fictional CLI package. It treats documented commands as text and never runs them.

```python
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
```

A clean result means these surfaces agree at a text-review level. A real release would still need callable tests, installed command tests, artifact inspection, and release approval.

## ⚠️ Common Mistakes

- Testing helpers but not the user-facing command contract.
- Letting README examples drift from metadata.
- Treating a documented command as proof that the command wrapper exists.
- Forgetting to mention Python version expectations.
- Claiming the package is release-ready because docs look polished.

## 💡 Reminder

Users trust packages when the public surfaces agree.

## 🧼 Clean-Code Lens

- Parse metadata structurally with `tomllib`.
- Keep README command extraction small and conservative.
- Make tests names explain behavior and risk.
- Keep blocker messages specific enough for action.
- Avoid running command strings from documentation.

## 🧪 Practice Tasks

1. Add a README example for `ticket-notes --help` and decide how to review it.
2. Add a warning when no test name mentions invalid input.
3. Add metadata review for project description.
4. Explain why command strings from docs should not be executed automatically.
5. Draft a test name that clearly describes CLI error behavior.

## ✅ Knowledge Check

1. Why should README usage match `[project.scripts]`?
2. Why does the example inspect test names?
3. What is still missing after this text-level review passes?
4. Why is executing README command text risky?
5. What does CLI behavior mean from a user's point of view?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: declared command, documented usage, user trust
END

QUESTION 2
BEGIN
  CONSIDER: behavior coverage signal, reviewable intent
END

QUESTION 3
BEGIN
  CONSIDER: callable tests, installed command, artifacts, approval
END

QUESTION 4
BEGIN
  CONSIDER: shell boundary, untrusted text, safe review
END

QUESTION 5
BEGIN
  CONSIDER: command name, arguments, output, errors
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Package polish is consistency across public surfaces.
- Documentation review should not execute command text.
- Tests should support the behavior users actually depend on.
