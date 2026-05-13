# What pyproject.toml Controls

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain `pyproject.toml` in everyday language.
- Identify the separate jobs of `[build-system]`, `[project]`, and `[tool]`.
- Parse a small `pyproject.toml` string with Python 3.14's `tomllib`.
- Avoid putting secrets, private paths, or unrelated settings into public package metadata.

## 🧠 Layman Explanation

Think of `pyproject.toml` as the label and instruction card taped to a box before it leaves your desk. The label says what the project is, what Python versions it expects, where its README is, and what tool should prepare the box for installation.

> Key mental model: `pyproject.toml` is not your whole project; it is the structured agreement that packaging tools read before they build or install the project.

TOML is a readable configuration format. It looks like simple headings and key-value pairs, but packaging tools treat those pairs as precise instructions.

## 🌍 Why This Matters

In real teams, a package may be installed by coworkers, CI servers, deployment scripts, or future maintainers who never watched you create it. A clear `pyproject.toml` helps them answer:

- What is this distribution called?
- Which Python versions are supported?
- Which build backend prepares the package?
- Which dependencies are required?
- Which package directories should be included?

Poor metadata creates wasted review time, broken installs, accidental publishing mistakes, and confusing imports.

## 📚 Concept Walkthrough

| Table | Plain Meaning | Practical Use |
|---|---|---|
| `[build-system]` | The tool that builds the package | Chooses a backend such as `setuptools.build_meta` or `hatchling.build`. |
| `[project]` | Public package identity | Stores name, version, description, dependencies, README, license, and Python requirements. |
| `[tool.*]` | Tool-specific settings | Gives formatter, linter, test, or backend options a safe namespace. |

### A Minimal Shape

```toml
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
description = "Summarize fictional support tickets for training."
readme = "README.md"
requires-python = ">=3.14"
```

This does not publish anything. It only describes the package so tools can understand it.

## 💻 Code Example

Python 3.14 includes `tomllib` for reading TOML. It reads TOML into dictionaries, which lets you inspect metadata before a build step.

```python
import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
description = "Summarize fictional support tickets for training."
readme = "README.md"
requires-python = ">=3.14"
"""


def summarize_pyproject(text: str) -> list[str]:
    data = tomllib.loads(text)
    build = data.get("build-system", {})
    project = data.get("project", {})

    return [
        f"distribution name: {project.get('name', '<missing>')}",
        f"version: {project.get('version', '<missing>')}",
        f"python support: {project.get('requires-python', '<missing>')}",
        f"build backend: {build.get('build-backend', '<missing>')}",
    ]


for line in summarize_pyproject(PYPROJECT_TEXT):
    print(line)
```

## ⚠️ Common Mistakes

- Treating `pyproject.toml` as a dumping ground for every project note.
- Confusing the distribution name, such as `support-ticket-summary`, with the import package, such as `support_ticket_summary`.
- Forgetting that metadata may become public when a package is published.
- Storing tokens, private repository URLs, local user folders, or customer examples in metadata fields.

## 💡 Reminder

Keep `pyproject.toml` boring, explicit, and reviewable. Packaging metadata is infrastructure, not a diary.

## 🧼 Clean-Code Lens

- Keep package identity fields easy to scan.
- Prefer static metadata while learning unless a backend-specific dynamic version workflow is truly needed.
- Use `[tool.*]` only for tool-specific configuration.
- Review metadata as carefully as source code because it affects installation behavior.

## 🧪 Practice Tasks

1. Write a three-sentence explanation of `[build-system]`, `[project]`, and `[tool]`.
2. Create a minimal `pyproject.toml` for a fictional package named `invoice-cleaner`.
3. List three kinds of data that should never appear in public package metadata.
4. Modify the code example so it reports whether the README field is present.

## ✅ Knowledge Check

1. What job does `pyproject.toml` perform in a Python package?
2. Why is `[project]` different from `[tool.black]` or `[tool.pytest.ini_options]`?
3. What problem can happen if a local Windows path is included in published metadata?
4. Why is `tomllib` useful even before you learn build commands?
5. What is the difference between describing a package and publishing a package?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: build tool, public identity, tool-specific settings
  WATCH: do not merge responsibilities
END

TASK 2
BEGIN
  INCLUDE: build-system, project name, version, description, readme, requires-python
  WATCH: distribution-name format
END

TASK 3
BEGIN
  CONSIDER: token, private URL, personal folder, customer data
  WATCH: metadata may become public
END

TASK 4
BEGIN
  READ: project table
  CHECK: readme key exists
  OUTPUT: simple present or missing message
END
```

## 🔗 Resources

- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [PyPA pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)

## 🧭 Takeaways

- `pyproject.toml` is the package's structured metadata and build configuration.
- `[build-system]`, `[project]`, and `[tool.*]` have different jobs.
- `tomllib` lets you inspect TOML safely from Python code.
- Metadata should be public-safe, precise, and easy to review.

