# README, License, Dependencies, And Classifiers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how README, license, dependency, and classifier metadata help users.
- Review metadata for private information and unsafe dependency choices.
- Distinguish runtime dependencies from development tools.
- Build a small metadata risk report with Python.

## 🧠 Layman Explanation

Package metadata is not only for computers. It also tells people whether the package is understandable, legally usable, compatible with their Python version, and reasonable to install.

> Key mental model: package metadata should reduce surprise for both tools and humans.

The README explains the package. The license explains permission. Dependencies explain what else the package needs. Classifiers add searchable signals about topic, Python version, audience, and development status.

## 🌍 Why This Matters

In real organizations, dependency and metadata review affects security, compliance, support, and deployment. A package with a hidden private dependency URL, vague license, or misleading classifier can block adoption even if the code works.

## 📚 Concept Walkthrough

| Metadata Area | Good Signal | Risk Signal |
|---|---|---|
| `readme` | Points to a real Markdown README | Missing, private path, or generated-only file. |
| `license` | Clear SPDX expression when chosen | Vague text, copied license mismatch, or unknown rights. |
| `dependencies` | Minimal runtime needs | Private indexes, tokens, broad unnecessary dependencies. |
| `classifiers` | Accurate Python and topic signals | Claims support that tests do not cover. |

### Example Metadata

```toml
[project]
name = "desk-audit-helper"
version = "0.1.0"
description = "Review fictional desk audit records for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
dependencies = []
classifiers = [
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.14",
  "Private :: Do Not Upload",
]
```

`Private :: Do Not Upload` is not a public PyPI classifier. It is shown here as a local reminder only. Real public classifiers must come from accepted classifier lists when publishing.

## 💻 Code Example

This review function looks for beginner-level metadata risks. It does not connect to package indexes or install anything.

```python
import tomllib


PYPROJECT_TEXT = """
[project]
name = "desk-audit-helper"
version = "0.1.0"
description = "Review fictional desk audit records for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
dependencies = []
classifiers = [
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.14",
]
"""


PRIVATE_MARKERS = ("token=", "password=", "C:\\\\Users\\\\", "/home/", "private-index")


def review_public_metadata(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project", {})
    issues: list[str] = []

    for field in ("readme", "license", "requires-python"):
        value = str(project.get(field, ""))
        if not value.strip():
            issues.append(f"Missing project.{field}.")

    dependencies = project.get("dependencies", [])
    if not isinstance(dependencies, list):
        issues.append("project.dependencies should be a list.")
        dependencies = []

    searchable_values = [str(project.get("readme", "")), *[str(item) for item in dependencies]]
    for value in searchable_values:
        lowered = value.lower()
        if any(marker.lower() in lowered for marker in PRIVATE_MARKERS):
            issues.append("Metadata appears to include private path, token, or private index detail.")
            break

    return issues


print(review_public_metadata(PYPROJECT_TEXT) or ["metadata looks public-safe for this lesson"])
```

## ⚠️ Common Mistakes

- Listing test tools and formatters as runtime dependencies.
- Copying license text or expressions without understanding the project owner's choice.
- Including private package-index URLs in metadata.
- Claiming Python versions in classifiers that the project is not tested against.
- Treating the README as optional because the code seems obvious.

## 💡 Reminder

Dependencies are promises to users. Keep runtime dependencies minimal and honest.

## 🧼 Clean-Code Lens

- Separate runtime dependencies from development tools.
- Keep README examples aligned with the public API.
- Make classifiers match tested support.
- Review metadata for privacy leaks before any artifact is shared.

## 🧪 Practice Tasks

1. Write metadata for a package that has no third-party runtime dependencies.
2. Explain why a formatter should not usually be in `project.dependencies`.
3. Add a private-marker check for an internal company domain.
4. Review a README path and decide whether it is portable.

## ✅ Knowledge Check

1. Why does `readme` matter to users of a package?
2. What is an SPDX license expression?
3. Why are runtime dependencies different from development tools?
4. What is risky about private-index URLs in metadata?
5. Why should classifiers match actual support and tests?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  INCLUDE: dependencies empty list or omitted by policy
  EXPLAIN: standard-library-only runtime
END

TASK 2
BEGIN
  COMPARE: runtime import, development workflow
  WATCH: user install burden
END

TASK 3
BEGIN
  ADD: marker string
  CHECK: readme and dependency values
END

TASK 4
BEGIN
  CHECK: relative path, no user folder, expected file
  WATCH: portable repository layout
END
```

## 🔗 Resources

- [PyPA pyproject.toml specification: project metadata fields](https://packaging.python.org/en/latest/specifications/pyproject-toml/#declaring-project-metadata-the-project-table)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Python Packaging User Guide: License Expression](https://packaging.python.org/en/latest/specifications/license-expression/)

## 🧭 Takeaways

- README, license, dependency, and classifier metadata shape user trust.
- Runtime dependencies should stay minimal and justified.
- Metadata must not leak private paths, tokens, or private indexes.
- Claims in metadata should match what the project can actually support.

