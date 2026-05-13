# Import-Package And Distribution-Name Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Distinguish a distribution package name from an import package name.
- Explain why names such as `ledger-tools` and `ledger_tools` can both be correct in different places.
- Review local metadata evidence for name mismatches.
- Write deterministic checks that help documentation, metadata, and imports stay aligned.

## 🧠 Layman Explanation

A Python project can have a store label and a code name. The store label is the distribution package name: what package tools and metadata talk about. The code name is the import package name: what Python code imports.

> Key mental model: users install distributions, but Python imports modules and packages.

For example, a project might publish metadata named `ledger-tools`, while code says `import ledger_tools`. The dash is normal in a distribution name; the underscore is normal in a Python import name.

## 🌍 Why This Matters

Name confusion creates bad READMEs, broken examples, failed support tickets, and fragile release checks. Package tests should verify that documented installation names, distribution metadata, import names, and entry-point declarations are intentionally connected.

Python's `importlib.metadata` can inspect installed distribution metadata in a real environment. This lesson uses local fictional metadata dictionaries so learners can practice the review logic without installing packages.

## 📚 Concept Walkthrough

| Name Type | Example | Where It Appears |
|---|---|---|
| Distribution package name | `ledger-tools` | Metadata, package indexes, install commands |
| Import package name | `ledger_tools` | `import ledger_tools` |
| CLI command name | `ledger-tools` | Console script entry point |
| Project display name | `Ledger Tools` | README prose, release notes |

One distribution can expose more than one import package. One import package can also be related to namespace-package behavior. Beginner projects should keep this simple and documented.

## 💻 Code Example

This example checks local name evidence for a fictional package. It does not call package tools or inspect the current Python environment.

```python
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class NameEvidence:
    distribution_name: str
    documented_install_name: str
    documented_import_names: tuple[str, ...]
    packaged_import_names: tuple[str, ...]
    cli_command_names: tuple[str, ...]


def normalize_distribution_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def is_valid_import_name(name: str) -> bool:
    parts = name.split(".")
    return all(part.isidentifier() for part in parts)


def review_name_evidence(evidence: NameEvidence) -> list[str]:
    issues: list[str] = []

    if normalize_distribution_name(evidence.distribution_name) != normalize_distribution_name(
        evidence.documented_install_name
    ):
        issues.append("Documented install name does not match distribution metadata")

    for import_name in evidence.documented_import_names:
        if not is_valid_import_name(import_name):
            issues.append(f"Documented import name is not importable Python syntax: {import_name}")

    missing_imports = set(evidence.documented_import_names) - set(evidence.packaged_import_names)
    for import_name in sorted(missing_imports):
        issues.append(f"Documented import is not listed as packaged: {import_name}")

    for command_name in evidence.cli_command_names:
        if " " in command_name or not command_name:
            issues.append(f"CLI command name is not command-friendly: {command_name!r}")

    return issues


if __name__ == "__main__":
    demo = NameEvidence(
        distribution_name="ledger-tools",
        documented_install_name="Ledger_Tools",
        documented_import_names=("ledger_tools", "ledger-tools"),
        packaged_import_names=("ledger_tools",),
        cli_command_names=("ledger-tools",),
    )

    for issue in review_name_evidence(demo):
        print(issue)
```

The install name passes after normalization, but `ledger-tools` fails as a documented import name because Python imports cannot use a dash.

## ⚠️ Common Mistakes

- Writing `import ledger-tools` in documentation.
- Assuming normalized distribution names are valid Python identifiers.
- Forgetting to test every documented import example.
- Treating CLI command names as if they must match import package names exactly.
- Using installed-environment metadata checks without controlling which environment is active.

## 💡 Reminder

Distribution names, import names, and command names are related promises. They are not the same promise.

## 🧼 Clean-Code Lens

- Normalize distribution names separately from import names.
- Validate import names with Python identifier rules.
- Compare documented examples against packaged evidence.
- Keep CLI command checks simple and explicit.
- Avoid querying the current environment unless the test intentionally targets it.

## 🧪 Practice Tasks

1. Add `ledger_tools.reports` as a documented import and predict whether it passes.
2. Change the documented install name to `ledger-utils` and explain the finding.
3. Add an empty CLI command name and predict the finding.
4. Write a README sentence that correctly separates install and import names.
5. Explain when a distribution might expose multiple import packages.

## ✅ Knowledge Check

1. What is a distribution package name used for?
2. What is an import package name used for?
3. Why is `ledger-tools` invalid in an `import` statement?
4. Why does the example normalize distribution names?
5. Why should documented import examples be checked against package evidence?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: metadata, package tools, install documentation
END

QUESTION 2
BEGIN
  CONSIDER: Python loading statement, modules, package namespace
END

QUESTION 3
BEGIN
  CONSIDER: dash, identifier rules, Python syntax
END

QUESTION 4
BEGIN
  CONSIDER: case, dash, underscore, metadata comparison
END

QUESTION 5
BEGIN
  CONSIDER: README accuracy, support burden, release confidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: importlib.metadata](https://docs.python.org/3.14/library/importlib.metadata.html)
- [Official Python 3.14 documentation: lexical analysis and identifiers](https://docs.python.org/3.14/reference/lexical_analysis.html#identifiers)
- [Python Packaging User Guide: Package name normalization](https://packaging.python.org/en/latest/specifications/name-normalization/)
- [Python Packaging User Guide: Core metadata specifications](https://packaging.python.org/en/latest/specifications/core-metadata/)

## 🧭 Takeaways

- A distribution name is not automatically an import name.
- Package tests should keep metadata, documentation, import examples, and CLI names aligned.
- Beginner projects should make naming boring, predictable, and easy to support.
