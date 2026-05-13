# Dependency Groups And Development Tools

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how development dependency groups differ from package extras.
- Read a `[dependency-groups]` table from `pyproject.toml`.
- Review group names, includes, duplicate normalized names, and cycles.
- Keep maintainer tools out of user runtime metadata.

## 🧠 Layman Explanation

Development tools are workshop tools. Users of a finished package usually do not need your lint tools, test runners, documentation builders, or coverage tools. Maintainers need them to build and check the project, but they are not part of the product's runtime.

> Key mental model: extras are user-facing feature bundles; dependency groups are maintainer-facing workbench bundles.

The `[dependency-groups]` table gives projects a standard place to describe groups such as `test`, `lint`, and `docs`. These groups are not included as built package metadata for normal users.

## 🌍 Why This Matters

Mixing development tools into runtime dependencies makes user installs heavier and noisier. It can also create conflicts when an application already uses different versions of the same tools. Clear dependency groups help maintainers reproduce the project workflow while keeping package metadata focused on user needs.

Dependency groups can include other groups. That is useful, but it means reviewers should watch for duplicate normalized names and include cycles.

## 📚 Concept Walkthrough

| Area | Extra | Dependency Group |
|---|---|---|
| Audience | Package users | Project maintainers |
| Location | `[project.optional-dependencies]` | `[dependency-groups]` |
| Built metadata | Becomes package metadata | Not included as built package metadata |
| Example | `charts`, `postgres` | `test`, `lint`, `docs` |
| Review risk | Public install interface drift | Tooling drift, cycles, duplicate group names |

## 💻 Code Example

This script reviews dependency group structure without installing anything. It handles simple string entries and `{include-group = "name"}` includes.

```python
from pathlib import Path
import re
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"

[dependency-groups]
test = ["pytest>=8", "coverage[toml]>=7"]
lint = ["ruff>=0.6"]
docs = ["sphinx>=8"]
quality = [{include-group = "test"}, {include-group = "lint"}]
"Quality" = ["mypy>=1.11"]
"""


def normalize_group_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_dependency_groups(path: Path) -> dict[str, list[object]]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    groups = data.get("dependency-groups", {})
    if not isinstance(groups, dict):
        return {}
    return {name: value for name, value in groups.items() if isinstance(name, str) and isinstance(value, list)}


def review_group_names(groups: dict[str, list[object]]) -> list[str]:
    findings: list[str] = []
    seen: dict[str, str] = {}

    for original_name in groups:
        normalized = normalize_group_name(original_name)
        previous = seen.get(normalized)
        if previous is not None:
            findings.append(f"{original_name}: duplicates normalized group name from {previous}")
        seen[normalized] = original_name

    return findings


def review_group_items(groups: dict[str, list[object]]) -> list[str]:
    findings: list[str] = []
    normalized_names = {normalize_group_name(name) for name in groups}

    for group_name, items in groups.items():
        for item in items:
            if isinstance(item, str):
                continue
            if isinstance(item, dict) and set(item) == {"include-group"}:
                included = normalize_group_name(str(item["include-group"]))
                if included not in normalized_names:
                    findings.append(f"{group_name}: includes missing group {item['include-group']}")
                continue
            findings.append(f"{group_name}: invalid group item {item!r}")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-dependency-groups/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    groups = read_dependency_groups(pyproject_path)
    findings = review_group_names(groups) + review_group_items(groups)

    for finding in findings:
        print(finding)


if __name__ == "__main__":
    main()
```

The duplicate `quality` and `Quality` names are a review finding because tools normalize names before comparison.

## ⚠️ Common Mistakes

- Placing `pytest`, linters, or documentation tools into runtime dependencies.
- Treating dependency groups as user-facing extras.
- Creating group names that differ only by case, underscores, hyphens, or periods.
- Creating include cycles such as `test` including `quality` while `quality` includes `test`.
- Assuming every installer supports dependency groups with the same command syntax.

## 💡 Reminder

Use dependency groups for maintainer workflows; use extras for user-visible optional features.

## 🧼 Clean-Code Lens

- Normalize group names before comparison.
- Keep group names boring and obvious: `test`, `lint`, `docs`, `dev`, `quality`.
- Review include relationships like a small graph.
- Keep group validation local and deterministic.
- Avoid showing private tool indexes, internal package names, or credentials in group examples.

## 🧪 Practice Tasks

1. Add a `security` dependency group with a fictional local checker name.
2. Add an invalid group item and predict the finding.
3. Extend the script to detect a direct include cycle.
4. Explain why `docs` belongs in dependency groups, not runtime dependencies.
5. Write a short README note that tells maintainers which groups exist without giving install commands for a specific tool.

## ✅ Knowledge Check

1. Who is the main audience for dependency groups?
2. Why are dependency groups different from extras?
3. Why do duplicate normalized group names matter?
4. What risk do include cycles create?
5. Why should a lesson avoid promising one universal command for installing dependency groups?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: maintainers, tests, linting, docs, local workflow
END

QUESTION 2
BEGIN
  CONSIDER: user feature metadata versus maintainer tooling table
END

QUESTION 3
BEGIN
  CONSIDER: normalization, tool comparison, ambiguity
END

QUESTION 4
BEGIN
  CONSIDER: recursive includes, unresolved group expansion, tool errors
END

QUESTION 5
BEGIN
  CONSIDER: specification versus tool-specific interface
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Dependency Groups](https://packaging.python.org/en/latest/specifications/dependency-groups/)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)

## 🧭 Takeaways

- Dependency groups are for maintainer tools and local workflows.
- Extras are for user-selectable package features.
- Group names and includes need validation because ambiguity grows quickly.

