# README As User Contract

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a README is part of package quality.
- Identify the minimum information a first-time user needs.
- Separate promises, setup steps, examples, and support boundaries.
- Build a small local checklist for README completeness.

## 🧠 Layman Explanation

A README is the front desk for a package. A user arrives with questions: What is this? Should I trust it? How do I install it? How do I try it safely? Where do I go when something breaks?

> Key mental model: a README is a promise to the next person who tries to use your package.

For a package, documentation is not decoration. It is part of whether the project can be installed, evaluated, supported, and maintained.

## 🌍 Why This Matters

In real work, a teammate or hiring reviewer may see the README before they read the code. A weak README makes even good code feel risky because the user cannot tell what the package does, what Python version it expects, or which command proves it works.

Good README files reduce support load. They also make release reviews easier because the documentation explains the same package name, version, commands, and boundaries that the metadata describes.

## 📚 Concept Walkthrough

| README Area | User Question | Professional Habit |
|---|---|---|
| Purpose | What problem does this solve? | Lead with the useful outcome |
| Requirements | What do I need first? | State Python version and assumptions |
| Installation | How do I set it up? | Document commands without hiding risk |
| Quickstart | What is the first useful result? | Give a small realistic example |
| Support | What if it fails? | Set issue, troubleshooting, and scope boundaries |
| Release evidence | Why should I trust this version? | Link docs, tests, changelog, and license |

## 💻 Code Example

This script checks whether a README contains a few essential user-facing sections. It does not judge writing quality yet; it only gives you a reliable first pass.

```python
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
```

The checklist is intentionally small. A later review still needs accuracy, examples, privacy, metadata consistency, and proofreading.

## ⚠️ Common Mistakes

- Writing a README that describes the author instead of the user problem.
- Showing installation steps without stating Python version assumptions.
- Giving a quickstart that depends on files the user does not have.
- Forgetting support boundaries such as what data not to paste into an issue.
- Treating a section checklist as proof that the documentation is good.

## 💡 Reminder

Start documentation from the user's first five minutes, not from the internal history of the project.

## 🧼 Clean-Code Lens

- Keep documentation checks small and explicit.
- Name required sections in one place.
- Return structured reports instead of only printing warnings.
- Keep generated practice files under `generated/`.
- Avoid checking private files or real customer data in beginner examples.

## 🧪 Practice Tasks

1. Add a `## License` requirement to the section checklist.
2. Create a README that intentionally misses `## Support` and predict the report.
3. Write a one-sentence purpose statement for a fictional CSV cleanup package.
4. List three pieces of information a user should include in a support issue.

## ✅ Knowledge Check

1. Why is a README part of package quality?
2. What user question does a quickstart answer?
3. Why should requirements appear near installation guidance?
4. Why is a section checklist only the first review step?
5. What private information should support instructions warn users not to share?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: first impression, installability, support, release trust
END

QUESTION 2
BEGIN
  CONSIDER: first useful result, smallest safe command, confidence
END

QUESTION 3
BEGIN
  CONSIDER: Python version, environment, dependencies, setup failure
END

QUESTION 4
BEGIN
  CONSIDER: presence versus accuracy, examples, privacy, metadata alignment
END

QUESTION 5
BEGIN
  CONSIDER: secrets, customer data, private paths, tokens, internal URLs
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Making a PyPI-friendly README](https://packaging.python.org/en/latest/guides/making-a-pypi-friendly-readme/)

## 🧭 Takeaways

- A README should answer real user questions quickly.
- Documentation quality affects release confidence.
- Structured local checks help reviewers catch missing sections early.

