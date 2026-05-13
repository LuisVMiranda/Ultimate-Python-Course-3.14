# Polished Package Layout Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Review a small `src`-layout package for portfolio readiness.
- Read project metadata from a fictional `pyproject.toml`.
- Connect distribution name, import package name, and source layout.
- Detect missing package files without installing anything.

## 🧠 Layman Explanation

A polished package layout is like a labeled storage shelf. A reviewer should be able to see where the source code lives, where tests live, where metadata lives, and how the public command points to the code.

> Key mental model: a package layout should make the project easy to inspect before it is easy to publish.

The goal is not clever structure. The goal is boring, predictable structure that future tools and teammates can understand.

## 🌍 Why This Matters

Python packaging has two names that beginners often mix up. The distribution name is the package project name, such as `ticket-notes`. The import package is the module path used in code, such as `ticket_notes`. A professional portfolio should make that relationship clear in metadata and file layout.

Using a `src` layout also helps learners avoid accidentally importing files from the project root during tests. This month does not install the package, but it still teaches the structure that makes installed-package testing easier later.

## 📚 Concept Walkthrough

| Concept | Example | Review Question |
|---|---|---|
| Distribution name | `ticket-notes` | Is this the project name in metadata? |
| Import package | `ticket_notes` | Does source code live under this package? |
| Source root | `src/` | Is package code separated from root files? |
| Entry point target | `ticket_notes.cli:main` | Does the target look like a callable path? |
| Public version | `0.1.0` | Does metadata provide a clear version? |

## 💻 Code Example

This example reviews metadata and expected layout from controlled text. It uses `tomllib`, which reads TOML but does not write it.

```python
from dataclasses import dataclass
import re
import tomllib


PYPROJECT = """
[build-system]
requires = ["example-backend==1.0.0"]
build-backend = "example_backend.build"

[project]
name = "ticket-notes"
version = "0.1.0"
description = "Format support-ticket notes for review."
requires-python = ">=3.14"
dependencies = []

[project.scripts]
ticket-notes = "ticket_notes.cli:main"
"""


@dataclass(frozen=True)
class LayoutReview:
    distribution_name: str
    import_package: str
    script_target: str
    blockers: tuple[str, ...]


def distribution_to_import_name(name: str) -> str:
    return name.replace("-", "_")


def valid_entry_point_target(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z_][\w.]*:[A-Za-z_]\w*", value))


def review_layout(pyproject_text: str, file_paths: set[str]) -> LayoutReview:
    data = tomllib.loads(pyproject_text)
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    name = str(project.get("name", ""))
    import_package = distribution_to_import_name(name)
    script_target = str(scripts.get(name, ""))

    blockers: list[str] = []
    if f"src/{import_package}/__init__.py" not in file_paths:
        blockers.append("Import package is missing from src layout")
    if f"src/{import_package}/cli.py" not in file_paths:
        blockers.append("CLI module is missing")
    if not valid_entry_point_target(script_target):
        blockers.append("Script entry point target is invalid")
    if not str(project.get("requires-python", "")).startswith(">=3.14"):
        blockers.append("Python requirement does not match course baseline")

    return LayoutReview(name, import_package, script_target, tuple(blockers))


paths = {"src/ticket_notes/__init__.py", "src/ticket_notes/cli.py", "tests/test_cli.py"}
print(review_layout(PYPROJECT, paths))
```

This review checks package shape and metadata consistency. It does not prove a built wheel works, and it does not contact a package index.

## ⚠️ Common Mistakes

- Expecting the distribution name and import package name to be identical.
- Defining a script entry point that points to a missing module.
- Letting tests import from the project root by accident.
- Omitting `requires-python` from metadata.
- Treating metadata parsing as a build or install test.

## 💡 Reminder

The layout should help reviewers find evidence quickly.

## 🧼 Clean-Code Lens

- Parse TOML with `tomllib` instead of string splitting.
- Keep name conversion in a small function.
- Use explicit blockers for missing files.
- Validate entry point shape before trusting it.
- Keep layout review independent from publishing concerns.

## 🧪 Practice Tasks

1. Add a blocker when the metadata version is empty.
2. Add a warning when the package has no `README.md`.
3. Make the script target check reject nested function names.
4. Explain when a distribution name and import name may differ.
5. Add a second expected module and decide if it is required or optional.

## ✅ Knowledge Check

1. What is the difference between a distribution name and an import package?
2. Why does the lesson prefer a `src` layout for portfolio work?
3. What does `tomllib` do in the example?
4. Why is `requires-python` part of the review?
5. What does the entry point target string describe?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: project metadata name, module path, hyphen versus underscore
END

QUESTION 2
BEGIN
  CONSIDER: clean inspection, installed behavior, root-import risk
END

QUESTION 3
BEGIN
  CONSIDER: TOML reading, structured metadata, no writing
END

QUESTION 4
BEGIN
  CONSIDER: baseline version, compatibility promise
END

QUESTION 5
BEGIN
  CONSIDER: command wrapper, module, callable
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: src layout versus flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- A polished package layout makes metadata, imports, and commands line up.
- `tomllib` is the correct standard-library reader for TOML metadata checks.
- Layout review is necessary evidence, but it is not a substitute for install and artifact testing.
