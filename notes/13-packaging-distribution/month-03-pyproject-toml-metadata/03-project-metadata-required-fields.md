# Project Metadata Required Fields

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the purpose of the `[project]` table.
- Identify the beginner-critical metadata fields for a build-ready package.
- Distinguish static metadata from dynamic metadata.
- Validate required fields with a small Python review function.

## 🧠 Layman Explanation

The `[project]` table is the public identity card for your package. It gives tools and humans the package name, version, short description, Python support range, README location, license expression, authors, and dependencies.

> Key mental model: `[project]` is what another person sees when they ask, "What is this package, and can I use it here?"

Some metadata can be computed by a backend, but static fields are easier for beginners to review because the value is right in the file.

## 🌍 Why This Matters

In a job setting, unclear metadata slows down code review and release work. A missing Python requirement can make users install the package on unsupported versions. A vague description can hide the real purpose. A missing version makes builds hard to compare.

## 📚 Concept Walkthrough

| Field | Why It Matters | Beginner Recommendation |
|---|---|---|
| `name` | Distribution identity | Required; choose a public-safe normalized name. |
| `version` | Release identity | Use a clear starter version such as `0.1.0`. |
| `description` | One-line summary | Keep it factual and short. |
| `readme` | Long description source | Point to `README.md`. |
| `requires-python` | Supported interpreter versions | Match the course baseline, such as `>=3.14`. |
| `license` | Legal permission signal | Use a valid SPDX expression only when chosen deliberately. |

### Static Versus Dynamic Metadata

| Style | Meaning | Starter Advice |
|---|---|---|
| Static | The value appears directly in `[project]` | Prefer this while learning. |
| Dynamic | Backend fills the value later | Use only after learning backend-specific rules. |

## 💻 Code Example

This code checks for a beginner-friendly set of required fields. It does not replace a real build backend; it teaches what reviewers should look for.

```python
import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "desk-audit-helper"
version = "0.1.0"
description = "Check fictional desk audit records for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
"""


REQUIRED_PROJECT_FIELDS = [
    "name",
    "version",
    "description",
    "readme",
    "requires-python",
]


def validate_project_fields(text: str) -> list[str]:
    data = tomllib.loads(text)
    project = data.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    issues: list[str] = []
    dynamic_fields = set(project.get("dynamic", []))

    for field in REQUIRED_PROJECT_FIELDS:
        has_static_value = bool(project.get(field))
        is_dynamic = field in dynamic_fields
        if not has_static_value and not is_dynamic:
            issues.append(f"Missing project.{field}.")

    if "name" in dynamic_fields:
        issues.append("project.name must be static, not dynamic.")

    return issues


for issue in validate_project_fields(PYPROJECT_TEXT):
    print(issue)
print("metadata review complete")
```

## ⚠️ Common Mistakes

- Using an import name like `desk_audit_helper` as the distribution name without thinking about public package naming.
- Leaving `requires-python` vague because the code happens to run on the author's machine.
- Marking fields as dynamic before understanding the backend's dynamic-version rules.
- Writing a description that sounds like marketing but does not explain what the package does.

## 💡 Reminder

Static metadata is not less professional. It is often the clearest option for small packages.

## 🧼 Clean-Code Lens

- Keep package descriptions honest and testable.
- Make the Python support range match code and CI reality.
- Use version numbers consistently in documentation, tags, and build artifacts.
- Never hide risky behavior behind vague metadata.

## 🧪 Practice Tasks

1. Draft a `[project]` table for a package named `training-ledger-checker`.
2. Explain why `project.name` should not be dynamic.
3. Add validation for a missing or empty `description`.
4. Write one good and one bad package description for the same project.

## ✅ Knowledge Check

1. Which `[project]` field is required to be static?
2. Why is `requires-python` important to users and CI systems?
3. What is the risk of marking `version` as dynamic before reading backend docs?
4. Why should a description be specific instead of promotional?
5. How does metadata help a reviewer before any package is built?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  INCLUDE: name, version, description, readme, requires-python
  CONSIDER: license and authors if chosen
END

TASK 2
BEGIN
  POINT: specification requires static name
  WATCH: identity must be known early
END

TASK 3
BEGIN
  READ: project dictionary
  CHECK: key exists and value has text
END

TASK 4
BEGIN
  GOOD: factual purpose and audience
  BAD: vague hype or hidden scope
END
```

## 🔗 Resources

- [PyPA pyproject.toml specification: project table](https://packaging.python.org/en/latest/specifications/pyproject-toml/#declaring-project-metadata-the-project-table)
- [Python Packaging User Guide: Basic information](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#basic-information)
- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)

## 🧭 Takeaways

- `[project]` carries the package's public identity.
- Static metadata is the best beginner default.
- `name`, `version`, `description`, `readme`, and `requires-python` deserve early review.
- Metadata quality affects installation, support, and release confidence.

