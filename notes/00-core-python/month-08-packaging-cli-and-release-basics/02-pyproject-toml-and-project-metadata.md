# 02 - `pyproject.toml` and Project Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what `pyproject.toml` does in a Python project.
- Identify the purpose of `[build-system]`, `[project]`, and `[project.scripts]`.
- Write beginner-friendly project metadata for a small package.
- Read TOML safely with Python's standard library.
- Avoid common metadata and dependency mistakes.

## 🧠 Layman Explanation

`pyproject.toml` is the label and instruction sheet for a Python project. It tells tools what the project is called, which Python versions it supports, what it depends on, how it is built, and which commands should appear after installation.

Without that file, tools have to guess. With it, the project becomes easier to install, inspect, build, and share.

> Mental model: `pyproject.toml` is not your program; it is the contract between your program and Python packaging tools.

## 🌍 Why This Matters

Professional Python projects need metadata because people and tools ask practical questions:

- What is this project named?
- Which Python versions can run it?
- Who maintains it?
- What does it install?
- Which build backend should package it?
- Which terminal commands should become available?
- Which dependencies are required?

Clear metadata saves time during onboarding, CI, deployment, and portfolio review.

## 📚 Concept Walkthrough

| Section | Plain Meaning | Practical Use |
|---|---|---|
| `[build-system]` | How build tools prepare the package | Choose backend such as Hatchling or Setuptools |
| `[project]` | Human and installer metadata | Name, version, description, Python requirement |
| `[project.urls]` | Useful links | Homepage, source, issues |
| `[project.scripts]` | Terminal commands to create | `taskcheck = "taskcheck.cli:main"` |
| `[tool.*]` | Tool-specific configuration | Formatter, linter, test tool settings |
| `dependencies` | Runtime packages needed after install | Third-party libraries required by the package |

The official packaging specification is strict about these sections because build tools from different projects need to understand the same file.

## 💻 Code Example

A minimal `pyproject.toml` for a small command-line package can look like this:

```toml
[build-system]
requires = ["hatchling >= 1.26"]
build-backend = "hatchling.build"

[project]
name = "taskcheck"
version = "0.1.0"
description = "Summarize Markdown task lists from the command line."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [
  { name = "Course Learner" }
]
dependencies = []

[project.scripts]
taskcheck = "taskcheck.cli:main"
```

The `taskcheck` command points to the `main` function inside `taskcheck/cli.py`. The function should return an integer exit code or call `SystemExit` intentionally from a small wrapper.

## 🧾 Reading TOML with Python

Python 3.14 includes `tomllib` for reading TOML. It does not write TOML, but it is enough for small validation checks.

```python
from pathlib import Path
import tomllib


def load_project_name(pyproject_path: Path) -> str:
    with pyproject_path.open("rb") as file:
        data = tomllib.load(file)

    project = data.get("project")
    if not isinstance(project, dict):
        raise ValueError("Missing [project] table")

    name = project.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Project name must be a non-empty string")

    return name
```

The file is opened in binary mode because `tomllib.load` expects a binary file object.

## 🧪 Realistic Example: Metadata Checklist

Before building a package, a small check can prevent embarrassing release mistakes:

```python
from pathlib import Path
import tomllib


REQUIRED_PROJECT_FIELDS = {
    "name",
    "version",
    "description",
    "readme",
    "requires-python",
}


def find_missing_project_fields(pyproject_path: Path) -> list[str]:
    with pyproject_path.open("rb") as file:
        data = tomllib.load(file)

    project = data.get("project", {})
    if not isinstance(project, dict):
        return sorted(REQUIRED_PROJECT_FIELDS)

    missing = []
    for field in REQUIRED_PROJECT_FIELDS:
        value = project.get(field)
        if value is None or value == "":
            missing.append(field)

    return sorted(missing)
```

This does not replace packaging tools. It gives beginners a clear way to inspect the project contract.

## 🔐 Safety and Supply-Chain Lens

Package metadata can create risk when it is sloppy:

- A misleading name can confuse users.
- A vague dependency range can install a future incompatible version.
- A private URL can leak company details.
- A copied author email can expose personal information.
- A command entry point can run code from an unexpected module.
- A package can accidentally include local data if the build configuration is careless.

Metadata should be boring, explicit, and honest.

## ⚠️ Common Mistakes

- Treating `pyproject.toml` as optional after a project grows beyond one script.
- Setting `requires-python` lower than the code actually supports.
- Putting development-only tools in runtime `dependencies`.
- Creating a console command that points to a missing function.
- Forgetting to update the version after changing behavior.
- Copying metadata from a tutorial without replacing names and links.
- Using package names that are too close to popular packages.

## 💡 Reminder

Good metadata helps tools help you. If the metadata lies, automation becomes unreliable.

## 🧼 Clean-Code Lens

- Keep the package name short, lowercase, and readable.
- Choose one build backend for beginner projects and keep its configuration minimal.
- Put runtime dependencies in `dependencies`; keep test and formatting tools separate.
- Use `requires-python` to match the course baseline and code examples.
- Keep `main()` importable so entry points can call it cleanly.
- Prefer static metadata until you have a real reason to make fields dynamic.

## 🧪 Practice Tasks

1. Write a `pyproject.toml` for `taskcheck` with name, version, description, readme, and Python requirement.
2. Add a `[project.scripts]` entry that points to `taskcheck.cli:main`.
3. Write a `find_missing_project_fields` check for required metadata.
4. Identify which package requirements belong in runtime `dependencies` and which belong in a development checklist.
5. Explain why a beginner package should not upload to the real PyPI as its first test.

## ✅ Knowledge Check

1. What job does `[build-system]` perform?
2. Why does `[project]` include both human-facing and tool-facing information?
3. Why is `requires-python = ">=3.14"` important in this course project?
4. What does `[project.scripts]` create?
5. Why should development tools usually stay out of runtime dependencies?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: build-system, project table, name, version, readme, requires-python
END

TASK 2
BEGIN
  CONSIDER: command name, object reference, taskcheck.cli:main
END

TASK 3
BEGIN
  CONSIDER: tomllib, binary open, dict validation, missing list
END

TASK 4
BEGIN
  CONSIDER: runtime import needs, tests, linters, docs tools
END

TASK 5
BEGIN
  CONSIDER: TestPyPI, name conflicts, irreversible public mistakes, token safety
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: backend requirements, metadata contract, interpreter compatibility, console command, dependency scope
END
```

## 🔗 Resources

- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- `pyproject.toml` is the central packaging configuration file.
- `[build-system]` tells build tools how to build the package.
- `[project]` tells installers and people what the project is.
- `[project.scripts]` creates installed terminal commands.
- Metadata should be accurate, minimal, and safe to share.

