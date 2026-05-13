# `pyproject.toml` and GUI Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what `pyproject.toml` tells packaging tools.
- Identify metadata that matters for a desktop application.
- Choose between command-line scripts and GUI scripts.
- Validate a small packaging configuration with Python's `tomllib`.

## 🧠 Layman Explanation

`pyproject.toml` is the label and instruction sheet on your project box. It says what the project is called, which Python versions it supports, what it needs, and which commands should appear after installation.

For desktop apps, one detail matters a lot on Windows: a normal script may open a terminal window, while a GUI script is intended for graphical launch.

> Key mental model: metadata is part of the product because install tools and users depend on it.

## 🌍 Why This Matters

A polished desktop utility can fail before the first button appears if metadata is careless. A missing Python version range can install the app on an unsupported interpreter. A CLI entry point can surprise Windows users with an extra console. An unclear dependency list makes support harder.

The Python Packaging User Guide documents `[project.scripts]` and `[project.gui-scripts]`. GUI scripts matter mainly on Windows, where they avoid terminal behavior for graphical applications.

| Metadata Field | Why It Matters |
|---|---|
| `name` | The installable project name |
| `version` | Lets users and support teams identify builds |
| `requires-python` | Prevents unsupported interpreter installs |
| `dependencies` | Declares required third-party packages |
| `[project.scripts]` | Installs terminal commands |
| `[project.gui-scripts]` | Installs GUI launch commands |

## 📚 Concept Walkthrough

A beginner desktop project should keep metadata honest and minimal. If the app uses only the standard library, the dependency list can be empty. If it requires Python 3.14 features such as new `pathlib.Path.copy()` helpers, `requires-python` should say so.

| Choice | Good Use | Caution |
|---|---|---|
| `requires-python = ">=3.14"` | Lessons using Python 3.14-only APIs | Too strict for code that works earlier |
| `[project.scripts]` | Terminal utilities and diagnostics | May show a console on Windows |
| `[project.gui-scripts]` | Tkinter launchers | Do not print important output only to terminal |
| Optional dependencies | Extra GUI themes or exporters | Avoid unnecessary supply-chain risk |

## 💻 Code Example

This example validates a small `pyproject.toml` string for a package-ready Tkinter app.

```python
from __future__ import annotations

import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "deskcheck"
version = "0.1.0"
description = "A small package-ready desktop checklist utility"
requires-python = ">=3.14"
dependencies = []

[project.gui-scripts]
deskcheck = "deskcheck.app:main"
"""


def load_project_metadata(text: str) -> dict[str, object]:
    return tomllib.loads(text)


def validate_desktop_pyproject(metadata: dict[str, object]) -> list[str]:
    errors: list[str] = []
    project = metadata.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    for required_key in ("name", "version", "requires-python"):
        if not project.get(required_key):
            errors.append(f"Missing project.{required_key}.")

    gui_scripts = project.get("gui-scripts")
    if not isinstance(gui_scripts, dict) or not gui_scripts:
        errors.append("Add [project.gui-scripts] for the desktop launcher.")

    dependencies = project.get("dependencies", [])
    if not isinstance(dependencies, list):
        errors.append("project.dependencies must be a list.")

    requires_python = str(project.get("requires-python", ""))
    if "3.14" not in requires_python:
        errors.append("This lesson expects Python 3.14 support to be declared.")

    return errors


def main() -> None:
    metadata = load_project_metadata(PYPROJECT_TEXT)
    errors = validate_desktop_pyproject(metadata)
    if errors:
        print("Packaging metadata needs work:")
        for error in errors:
            print(f"- {error}")
    else:
        project = metadata["project"]
        print(f"{project['name']} {project['version']} metadata looks ready.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Forgetting `requires-python` even though the code uses Python 3.14-only features.
- Putting a GUI launcher under `[project.scripts]` when `[project.gui-scripts]` is a better Windows fit.
- Adding dependencies that are not actually imported.
- Treating metadata validation as a replacement for running the app.
- Publishing real author emails or internal URLs in practice projects without permission.

## 💡 Reminder

Good metadata should be boring, accurate, and easy for another developer to verify.

## 🧼 Clean-Code Lens

- Keep launcher functions small.
- Make `main()` return an exit code when it is used as a CLI command.
- Keep GUI-only behavior inside the GUI launcher path.
- Declare only dependencies that the package genuinely needs.
- Keep private organization names, internal paths, and personal data out of public practice metadata.

## 🧪 Practice Tasks

1. Write a `pyproject.toml` sketch for a package named `localnotes`.
2. Add both a CLI smoke-check script and a GUI script entry point in the sketch.
3. Explain what should change if your app supports Python 3.12 through 3.14.
4. Add a metadata validation rule that rejects empty descriptions.

## ✅ Knowledge Check

1. What problem does `requires-python` solve?
2. Why can `[project.gui-scripts]` be better for a Tkinter app on Windows?
3. Why should dependencies stay minimal?
4. What can `tomllib` validate, and what can it not validate?
5. Why is version metadata useful for support?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  INCLUDE: build-system, project name, version, requires-python
END

TASK 2
BEGIN
  ADD: [project.scripts] localnotes-check
  ADD: [project.gui-scripts] localnotes
END

TASK 3
BEGIN
  SET: requires-python >=3.12
  AVOID: Python 3.14-only APIs or guard them
END

TASK 4
BEGIN
  CHECK: project.description is string and not blank
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: interpreter compatibility, Windows GUI behavior, supply-chain surface, parse not build, traceable releases
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- `pyproject.toml` is a contract with packaging tools.
- GUI apps should use GUI entry points when appropriate.
- Metadata should reflect real interpreter and dependency requirements.
- `tomllib` is useful for validating configuration shape before a build.
