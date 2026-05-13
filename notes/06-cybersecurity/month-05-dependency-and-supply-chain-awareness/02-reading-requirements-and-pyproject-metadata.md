# 02 - Reading Requirements and Pyproject Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read approved local `requirements.txt` files safely.
- Read approved local `pyproject.toml` dependency metadata with `tomllib`.
- Explain the difference between project metadata and installed package metadata.
- Extract dependency names without installing packages.
- Handle malformed dependency files as data quality issues.

## 🧠 Layman Explanation

A dependency file is a shopping list. It tells tools what ingredients a project expects. A `requirements.txt` file is often a plain list, while `pyproject.toml` is a structured project description that can include dependencies, optional groups, build-system settings, and tool configuration.

Reading the list is different from buying the items. In this lesson, Python reads approved local text. It does not download or install anything.

> Mental model: first read the shopping list; do not place an order while you are still auditing.

## 🌍 Why This Matters

Security and engineering teams often need to review dependency files in pull requests, audits, and incident follow-ups. A reviewer should know what file was read, what dependencies were declared, and which lines could not be parsed.

Python 3.14 includes `tomllib` for reading TOML files. The Python Packaging User Guide documents how `pyproject.toml` stores project metadata and dependency declarations. Combining those sources lets learners inspect modern Python project files without adding a third-party parser.

## 📚 Concept Walkthrough

| File | Typical Role | Review Concern |
|---|---|---|
| `requirements.txt` | Installer input or exported environment list | Bare names, broad ranges, direct URLs |
| `pyproject.toml` | Project and tool metadata | Dependencies, optional dependencies, build requirements |
| Lockfile | Resolved environment record | Exact versions and reproducibility evidence |
| Installed metadata | What is present in an environment | May differ from source files if environment drifted |

Different tools use these files differently. A dependency reporter should say what it inspected instead of pretending to understand every build workflow.

## 💻 Code Example

```python
from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeclaredDependency:
    name: str
    raw: str
    source: str
    group: str


def normalize_name(raw_name: str) -> str:
    return raw_name.strip().lower().replace("_", "-")


def dependency_name(requirement: str) -> str:
    cleaned = requirement.strip()
    if " @ " in cleaned:
        cleaned = cleaned.split(" @ ", 1)[0]
    for marker in ["==", "~=", ">=", "<=", "!=", ">", "<", ";", "["]:
        if marker in cleaned:
            cleaned = cleaned.split(marker, 1)[0]
    return normalize_name(cleaned)


def parse_requirements_text(text: str, source: str) -> list[DeclaredDependency]:
    dependencies: list[DeclaredDependency] = []
    for line in text.splitlines():
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        if cleaned.startswith("-"):
            dependencies.append(DeclaredDependency("tool-option", cleaned, source, "requirements-option"))
            continue
        dependencies.append(DeclaredDependency(dependency_name(cleaned), cleaned, source, "runtime"))
    return dependencies


def parse_pyproject_text(text: str, source: str) -> list[DeclaredDependency]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    dependencies: list[DeclaredDependency] = []

    for requirement in project.get("dependencies", []):
        dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, "project.dependencies"))

    optional = project.get("optional-dependencies", {})
    if isinstance(optional, dict):
        for group, requirements in optional.items():
            for requirement in requirements:
                dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, f"optional.{group}"))

    build_system = data.get("build-system", {})
    for requirement in build_system.get("requires", []):
        dependencies.append(DeclaredDependency(dependency_name(requirement), requirement, source, "build-system.requires"))

    return dependencies


workspace = Path(".verification-temp/cyber-month05-metadata")
workspace.mkdir(parents=True, exist_ok=True)
(workspace / "requirements.txt").write_text("requests==2.32.0\npytest>=8\n", encoding="utf-8")
(workspace / "pyproject.toml").write_text(
    """
[build-system]
requires = ["setuptools>=70"]

[project]
name = "training-app"
dependencies = ["httpx>=0.27", "rich==13.7.1"]

[project.optional-dependencies]
test = ["pytest>=8"]
""".strip(),
    encoding="utf-8",
)

found = []
found.extend(parse_requirements_text((workspace / "requirements.txt").read_text(encoding="utf-8"), "requirements.txt"))
found.extend(parse_pyproject_text((workspace / "pyproject.toml").read_text(encoding="utf-8"), "pyproject.toml"))

for dependency in found:
    print(dependency)
```

The parser is intentionally small. Real packaging syntax has more details, but this is enough to teach local review without installing packages.

## ⚠️ Common Mistakes

- Assuming `requirements.txt` and `pyproject.toml` always mean the same thing.
- Installing dependencies just to learn their names.
- Treating a malformed TOML file as a security incident instead of a data quality problem.
- Ignoring build-system requirements.
- Forgetting optional dependency groups such as `test`, `dev`, or `docs`.

## 💡 Reminder

Dependency review starts with exact input: file path, group, raw line, normalized name, and parse status.

## 🧼 Clean-Code Lens

- Keep file reading outside the parsing function.
- Return structured dependency records.
- Preserve the raw dependency string for reviewer context.
- Normalize names before comparisons.
- Report parser errors without exposing unrelated file contents.

## 🧪 Practice Tasks

1. Add a `source_line` number for requirements entries.
2. Add parser handling for environment markers after `;`.
3. Add a label for `build-system.requires` entries.
4. Add one test for a malformed TOML string.
5. Explain why the example uses local fixture files.

## ✅ Knowledge Check

1. What is the main difference between `requirements.txt` and `pyproject.toml`?
2. Why does the example preserve the raw dependency string?
3. Why should optional dependencies be reviewed?
4. What does `tomllib` provide in Python 3.14?
5. Why is parsing safer than installing during a first-pass review?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: plain installer list, structured project metadata
END

CHECK 2
BEGIN
  CONSIDER: evidence, exact reviewer context, avoid losing markers
END

CHECK 3
BEGIN
  CONSIDER: tests, docs, development tools, build exposure
END

CHECK 4
BEGIN
  CONSIDER: standard-library TOML reader, binary file reading, pyproject
END

CHECK 5
BEGIN
  CONSIDER: no code execution, no downloads, local evidence
END
```

## 🔗 Resources

- [Python 3.14 `tomllib`](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)

## 🧭 Takeaways

- Modern Python dependency review often starts with `requirements.txt` and `pyproject.toml`.
- `tomllib` lets you read TOML safely with the standard library.
- A good parser records what it saw and what it could not understand.
