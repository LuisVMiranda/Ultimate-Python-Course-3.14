# Optional Dependencies And Extras

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what optional dependencies and extras are.
- Decide when a feature should become an extra instead of a runtime dependency.
- Read `[project.optional-dependencies]` from `pyproject.toml`.
- Review extra names, dependency lists, and feature documentation locally.

## 🧠 Layman Explanation

Optional dependencies are like add-on kits. A basic tool should work for its normal job. If a user wants charts, a database adapter, or a rich terminal interface, they can choose the add-on that installs those extra pieces.

> Key mental model: extras let users choose feature bundles without making every install carry every feature.

The important word is feature. An extra should map to something a user can understand, such as `charts`, `postgres`, or `cli`. It should not become a dumping ground for unrelated packages.

## 🌍 Why This Matters

Optional dependencies keep packages lighter and reduce unnecessary dependency exposure. They also make user support clearer: if someone did not install the `charts` extra, the package should explain that the chart feature is unavailable instead of crashing with a confusing import error.

For maintainers, extras need review because they become public install interfaces. Renaming or removing an extra can break documentation, examples, and user scripts.

## 📚 Concept Walkthrough

| Choice | Meaning | Good Review Question |
|---|---|---|
| Runtime dependency | Always installed with the package | Does the package fail without it? |
| Extra | Named optional feature bundle | Can a user understand the feature name? |
| Optional import | Import performed only when feature runs | Does the error message explain how to install the extra? |
| Feature boundary | Code path isolated behind the optional feature | Can the base package work without the extra? |
| Extra documentation | README or docs mention install and purpose | Does documentation match metadata? |

## 💻 Code Example

This local reviewer checks optional dependency groups in a fictional `pyproject.toml`. It looks for empty extras, vague names, duplicate dependency text, and missing feature notes.

```python
from pathlib import Path
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"
dependencies = ["python-dateutil>=2.9"]

[project.optional-dependencies]
charts = ["matplotlib>=3.9"]
postgres = ["psycopg[binary]>=3.2"]
all = ["matplotlib>=3.9", "psycopg[binary]>=3.2"]
misc = []
"""

FEATURE_NOTES = {
    "charts": "Render fictional ledger summaries as local image files.",
    "postgres": "Connect to a controlled training database adapter.",
    "all": "Install every optional user-facing feature.",
}


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_optional_dependencies(path: Path) -> dict[str, list[str]]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    optional = project.get("optional-dependencies", {})
    if not isinstance(optional, dict):
        return {}
    return {
        name: values
        for name, values in optional.items()
        if isinstance(name, str) and isinstance(values, list)
    }


def review_extras(optional: dict[str, list[str]], feature_notes: dict[str, str]) -> list[str]:
    findings: list[str] = []

    for extra_name, dependencies in sorted(optional.items()):
        if extra_name not in feature_notes:
            findings.append(f"{extra_name}: missing feature note")
        if extra_name in {"misc", "other", "stuff"}:
            findings.append(f"{extra_name}: vague extra name")
        if not dependencies:
            findings.append(f"{extra_name}: empty dependency list")
        if any(not isinstance(item, str) or not item.strip() for item in dependencies):
            findings.append(f"{extra_name}: invalid dependency text")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-optional-dependencies/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    optional = read_optional_dependencies(pyproject_path)

    for finding in review_extras(optional, FEATURE_NOTES):
        print(finding)


if __name__ == "__main__":
    main()
```

The script treats extras as public feature names. It does not decide whether `matplotlib` or `psycopg` is currently available or safe.

## ⚠️ Common Mistakes

- Putting every dependency into base runtime dependencies because it feels simpler.
- Naming extras after internal team habits instead of user-visible features.
- Importing optional packages at module import time, which breaks the base package.
- Documenting an extra in the README but forgetting it in `pyproject.toml`.
- Treating an `all` extra as a substitute for testing each feature boundary.

## 💡 Reminder

An extra should answer a user question: "What feature do I get if I install this?"

## 🧼 Clean-Code Lens

- Keep optional imports inside the feature that needs them.
- Raise clear errors that mention the relevant extra name.
- Keep extras small enough to understand.
- Document optional features in the same words used by metadata.
- Avoid optional examples that require private databases, private indexes, real credentials, or real customer data.

## 🧪 Practice Tasks

1. Add a `pdf` extra and write a one-sentence feature note.
2. Rename `misc` to a feature-specific name and explain the improvement.
3. Add a README snippet that documents `ledger-tools[charts]`.
4. Write a function that checks for extras documented in README text but missing from metadata.
5. Explain why optional imports should not run during normal package import.

## ✅ Knowledge Check

1. What is an extra?
2. Why can optional dependencies improve the base install experience?
3. What makes an extra name vague?
4. Why should an optional feature have a clear error message when the dependency is missing?
5. What does this reviewer intentionally avoid doing?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: named feature bundle, optional-dependencies, user-selected install
END

QUESTION 2
BEGIN
  CONSIDER: fewer packages, smaller surface, feature choice
END

QUESTION 3
BEGIN
  CONSIDER: misc, stuff, internal naming, unclear user value
END

QUESTION 4
BEGIN
  CONSIDER: install guidance, feature boundary, support clarity
END

QUESTION 5
BEGIN
  CONSIDER: package availability, vulnerability state, full dependency grammar
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)

## 🧭 Takeaways

- Extras are public feature bundles, not miscellaneous buckets.
- Optional dependencies keep base installs lighter when feature boundaries are clean.
- Metadata, documentation, imports, and tests must agree on optional features.

