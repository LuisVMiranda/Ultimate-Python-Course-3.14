# Source Discovery And Package Names

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Distinguish distribution package names from import package names.
- Explain why `src/` layout is common in packaging workflows.
- Review package discovery settings without importing untrusted code.
- Connect metadata choices to the actual files that will be packaged.

## 🧠 Layman Explanation

A distribution package is what a person installs. An import package is what Python imports. The names are often related, but they are not the same object.

> Key mental model: `pip install support-ticket-summary` may give Python code that imports as `support_ticket_summary`.

Source discovery is the process a build backend uses to decide which Python packages and modules belong inside the final artifact.

## 🌍 Why This Matters

Many packaging bugs are not syntax bugs. They are shape bugs:

- The metadata name looks right, but the source directory is missing.
- Tests import the local folder accidentally, but installed users cannot.
- The package includes extra scratch files.
- The project publishes an import package name that does not match documentation.

A professional review checks both the `pyproject.toml` metadata and the source tree.

## 📚 Concept Walkthrough

| Term | Meaning | Example |
|---|---|---|
| Distribution package | Installable project identity | `support-ticket-summary` |
| Import package | Python package imported in code | `support_ticket_summary` |
| Source layout | Where package code lives | `src/support_ticket_summary/` |
| Package discovery | Backend rules for included packages | `where = ["src"]` |

### Conservative Starter Layout

```text
support-ticket-summary/
  pyproject.toml
  README.md
  LICENSE
  src/
    support_ticket_summary/
      __init__.py
      reports.py
  tests/
    test_reports.py
```

The `src/` layout helps reveal when tests rely on the installed package shape instead of accidentally importing files from the repository root.

## 💻 Code Example

This example inspects package discovery intent without importing the package. That matters because import-time code can have side effects in poorly designed projects.

```python
import re
import tomllib
from pathlib import PurePosixPath


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
requires-python = ">=3.14"

[tool.setuptools.packages.find]
where = ["src"]
"""


def distribution_to_import_guess(distribution_name: str) -> str:
    lowered = distribution_name.lower()
    return re.sub(r"[-.]+", "_", lowered)


def review_source_discovery(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    package_name = str(project.get("name", ""))
    expected_import = distribution_to_import_guess(package_name)
    find_config = data.get("tool", {}).get("setuptools", {}).get("packages", {}).get("find", {})
    where = find_config.get("where", [])

    issues: list[str] = []
    if not package_name:
        issues.append("Missing project.name.")
    if where != ["src"]:
        issues.append("Expected package discovery to look in src for this lesson.")

    expected_path = PurePosixPath("src") / expected_import / "__init__.py"
    print(f"expected import package marker: {expected_path}")
    return issues


print(review_source_discovery(PYPROJECT_TEXT))
```

## ⚠️ Common Mistakes

- Assuming every hyphenated distribution name imports with the same spelling.
- Testing only from the repository root and missing packaging errors.
- Importing a package during a metadata audit and triggering unexpected side effects.
- Publishing packages that include scratch folders, generated outputs, or test fixtures not meant for users.

## 💡 Reminder

The package name users install and the module name Python imports should be documented as two related but separate names.

## 🧼 Clean-Code Lens

- Keep import packages import-safe: avoid network calls, file writes, and environment reads at import time.
- Keep generated files outside source packages unless they are intentional package data.
- Make public import paths stable before publishing.
- Use tests to confirm installed behavior in later months.

## 🧪 Practice Tasks

1. Convert `training-ledger-checker` into a likely import package name.
2. Draw a `src/` layout for a package that imports as `training_ledger_checker`.
3. Explain why importing a package during metadata review can be risky.
4. Add a check that warns if the guessed import name contains spaces.

## ✅ Knowledge Check

1. What is the difference between a distribution package and an import package?
2. Why can `src/` layout catch mistakes that flat layout may hide?
3. Why should metadata tools avoid importing untrusted project code?
4. What does package discovery decide?
5. Why should generated output usually stay outside import packages?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  NORMALIZE: lowercase, hyphen to underscore
  WATCH: guess needs confirmation
END

TASK 2
BEGIN
  INCLUDE: pyproject, src folder, package folder, __init__.py
  SEPARATE: tests from source
END

TASK 3
BEGIN
  CONSIDER: module-load side effects, secrets, files, network
  PREFER: parse metadata and inspect paths
END

TASK 4
BEGIN
  CHECK: guessed name characters
  REPORT: invalid module name risk
END
```

## 🔗 Resources

- [Python Packaging User Guide: Distribution package versus import package](https://packaging.python.org/en/latest/discussions/distribution-package-vs-import-package/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Official Python 3.14 import system documentation](https://docs.python.org/3.14/reference/import.html)

## 🧭 Takeaways

- Install names and import names are related but not identical.
- `src/` layout makes packaging boundaries more honest.
- Metadata review should inspect configuration and paths before importing project code.
- Package discovery settings should match the actual source tree.
