# Project Layout, Pyproject, And Environments

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why Python projects use metadata files.
- Read basic `pyproject.toml` data with Python 3.14's `tomllib`.
- Separate source code, assets, tests, and release output.
- Describe why virtual environments should be recreated, not copied.

## 🧠 Layman Explanation

Project metadata is a label on the box. It tells tools and teammates what the project is called, what Python version it expects, and where the launch command lives. Without the label, every person has to guess.

> Key mental model: `pyproject.toml` is the project's machine-readable introduction.

## 🌍 Why This Matters

Game projects become confusing when code, assets, test files, build output, and local environment folders are mixed together. A clean layout makes packaging easier and keeps beginners from accidentally shipping caches or private files.

| Folder or file | Purpose | Release rule |
|---|---|---|
| `src/game_name/` | Importable game package | Include |
| `assets/` | Local game data | Include only declared assets |
| `tests/` | Verification code | Usually exclude from player build |
| `.venv/` | Local environment | Do not include |
| `dist/` | Build output | Recreate when needed |
| `pyproject.toml` | Metadata and build settings | Keep reviewed |

## 📚 Concept Walkthrough

In Python 3.14, `tomllib` can read TOML data. It does not write TOML, which is fine for release checks: most release scripts only need to inspect metadata and fail early when required fields are missing.

## 💻 Code Example

```python
import tomllib
from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectMetadata:
    name: str
    version: str
    requires_python: str
    scripts: tuple[str, ...]


def read_project_metadata(toml_text: str) -> ProjectMetadata:
    data = tomllib.loads(toml_text)
    project = data.get("project", {})
    scripts = data.get("project", {}).get("scripts", {})
    return ProjectMetadata(
        name=str(project.get("name", "")).strip(),
        version=str(project.get("version", "")).strip(),
        requires_python=str(project.get("requires-python", "")).strip(),
        scripts=tuple(sorted(scripts)),
    )


def metadata_issues(metadata: ProjectMetadata) -> list[str]:
    issues: list[str] = []
    if not metadata.name:
        issues.append("missing project.name")
    if not metadata.version:
        issues.append("missing project.version")
    if "3.14" not in metadata.requires_python:
        issues.append("requires-python should mention Python 3.14 for this course")
    if not metadata.scripts:
        issues.append("no player launch script declared")
    return issues


def main() -> None:
    sample = """
[project]
name = "star-orchard"
version = "0.1.0"
requires-python = ">=3.14"

[project.scripts]
star-orchard = "star_orchard.__main__:main"
"""
    metadata = read_project_metadata(sample)
    print(metadata)
    print(metadata_issues(metadata))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating `.venv/` as part of the project instead of a disposable environment.
- Forgetting `requires-python`, which tells tools and humans what interpreter version is expected.
- Letting `dist/` output become the source of truth.
- Hard-coding launch commands in documentation but not metadata.
- Shipping tests, caches, and local reports without reviewing them.

## 💡 Reminder

Keep the source tree boring and predictable. Packaging gets easier when the layout is clear.

## 🧼 Clean-Code Lens

- Parse metadata with `tomllib` instead of brittle line splitting.
- Use small validation functions that return clear issue lists.
- Keep source, tests, assets, and generated artifacts in separate folders.
- Do not assume an activated virtual environment; call the intended Python explicitly in real release scripts.

## 🧪 Practice Tasks

1. Draft a simple layout for a game named `coin_cavern`.
2. Write a minimal `pyproject.toml` with `name`, `version`, `requires-python`, and one script.
3. Add a metadata check for an empty version string.
4. Explain why `.venv/` should not be copied into a release folder.

## ✅ Knowledge Check

1. What problem does `pyproject.toml` solve?
2. Why is `tomllib` safer than manual string splitting for TOML?
3. What does `requires-python` communicate?
4. Why should build output be recreated instead of edited by hand?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: metadata, tool communication, repeatable packaging
END

CHECK 2
BEGIN
  CONSIDER: structured format, nested tables, fewer parsing mistakes
END

CHECK 3
BEGIN
  CONSIDER: interpreter compatibility, Python 3.14 baseline
END

CHECK 4
BEGIN
  CONSIDER: generated artifact, source of truth, reproducibility
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Project metadata helps people and tools launch the game consistently.
- Virtual environments are recreated, not shipped.
- Clean folder boundaries reduce packaging mistakes.
