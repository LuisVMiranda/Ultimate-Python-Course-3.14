# Installation And Quickstart Sections

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write installation guidance that states assumptions clearly.
- Explain the difference between documenting a command and executing a command.
- Design a quickstart that uses local, fictional, reproducible inputs.
- Validate that a README includes a setup path and a first useful action.

## 🧠 Layman Explanation

Installation is the doorway. Quickstart is the first step inside. If either one is confusing, the user may never discover whether the package is useful.

> Key mental model: installation gets the tool onto the machine; quickstart proves the tool can do one useful thing.

In beginner packaging work, it is fine to document commands without running them from Python code. A README can say what a user should type later, while your validation script only checks that the documentation is complete and safe.

## 🌍 Why This Matters

Professional packages usually support multiple setup paths: local development, installed CLI usage, and sometimes published package installation. A beginner README should not pretend all of those are the same. It should make the local practice path clear and avoid exposing credentials, private indexes, or machine-specific paths.

Clear quickstarts also help job-market portfolio reviewers. They can see the package purpose, the command shape, and the expected output without reverse-engineering the source tree.

## 📚 Concept Walkthrough

| Section | Should Include | Should Avoid |
|---|---|---|
| Requirements | Python version, operating assumptions, safe sample input | Hidden dependencies and private paths |
| Installation | Virtual environment note, local install command as text | Credentials, private indexes, automatic shell execution |
| Quickstart | One command, one input, one expected result | Long workflows with many missing files |
| Verification | How to run tests or a demo command | Claims that were not checked |

## 💻 Code Example

This local validator looks for documented command blocks and rejects risky documentation markers. It reads README text; it does not run the commands.

```python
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
```

Notice that the script treats commands as documentation evidence. Running installation commands belongs in a separate controlled test or release workflow.

## ⚠️ Common Mistakes

- Mixing local development installation with published package installation without labels.
- Including private package-index URLs in a public README.
- Writing quickstarts that depend on secret files, personal folders, or live services.
- Forgetting to show an expected result.
- Letting Python code execute shell commands just to validate documentation text.

## 💡 Reminder

The safest beginner documentation validator reads commands as text; it does not run them.

## 🧼 Clean-Code Lens

- Parse command blocks with a narrow helper function.
- Keep risky-marker lists explicit and reviewable.
- Separate command discovery from README scoring.
- Prefer sample data paths such as `examples/sample.csv`.
- Keep install guidance honest about what has and has not been tested.

## 🧪 Practice Tasks

1. Add support for `python -m ledger_tools` as an accepted quickstart command.
2. Add a risky marker for a fictional private host name.
3. Write a quickstart for a package that formats invoice CSV files.
4. Add an expected-output line check to the validator.

## ✅ Knowledge Check

1. Why should a README distinguish installation from quickstart?
2. Why should a documentation validator avoid executing shell commands?
3. What makes a quickstart reproducible?
4. Why are private package indexes risky in public documentation?
5. What should an expected result tell the user?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: setup versus first useful action, user confidence
END

QUESTION 2
BEGIN
  CONSIDER: safety, side effects, credentials, separate test gate
END

QUESTION 3
BEGIN
  CONSIDER: local sample input, clear command, stable expected output
END

QUESTION 4
BEGIN
  CONSIDER: credentials, internal infrastructure, supply-chain confusion
END

QUESTION 5
BEGIN
  CONSIDER: success signal, summary, warnings, next step
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Installing packages](https://packaging.python.org/en/latest/tutorials/installing-packages/)
- [Python Packaging User Guide: Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Installation and quickstart sections solve different user problems.
- Documented commands should be safe, labeled, and reproducible.
- Beginner validators should review command text without running shell commands.
