# Build-System Table And Backends

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why build tools need a `[build-system]` table.
- Identify `requires` and `build-backend` in a package configuration.
- Compare common backend choices without turning the lesson into tool worship.
- Validate a backend table with a small Python function.

## 🧠 Layman Explanation

If `pyproject.toml` is the instruction card, `[build-system]` is the line that says which workshop is allowed to assemble the package. It tells the installer which backend package must be available and which backend object should run the build.

> Key mental model: `[build-system]` answers "who builds this project?" before any source code is packaged.

The backend is not the package itself. It is the tool that turns your source tree and metadata into installable artifacts.

## 🌍 Why This Matters

Professional teams want builds that are repeatable. A reviewer should not need to guess whether the project depends on setuptools, Hatchling, Flit, PDM, or another backend. When the build backend is explicit, CI and teammates can build the same project shape with fewer hidden assumptions.

## 📚 Concept Walkthrough

| Field | Meaning | Beginner Rule |
|---|---|---|
| `requires` | Packages needed to run the build backend | Pin a reasonable lower bound from the backend docs. |
| `build-backend` | Import path used by build frontends | Copy the backend's documented value exactly. |
| Backend package | Tool dependency, not runtime dependency | Do not list it under `[project.dependencies]` unless your app imports it. |

### Common Backend Examples

| Backend | Example `build-backend` | When It Commonly Appears |
|---|---|---|
| setuptools | `setuptools.build_meta` | Mature projects, broad compatibility, many options. |
| Hatchling | `hatchling.build` | Modern lightweight packaging workflows. |
| Flit | `flit_core.buildapi` | Simple pure-Python packages. |

This course uses conservative examples first. Later months can compare build artifacts and release workflows.

## 💻 Code Example

This validator checks only the beginner-level contract: the table exists, the backend is a non-empty string, and `requires` is a non-empty list of strings.

```python
import tomllib


PYPROJECT_TEXT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "fictional-report-tools"
version = "0.1.0"
requires-python = ">=3.14"
"""


def validate_build_system(text: str) -> list[str]:
    data = tomllib.loads(text)
    build_system = data.get("build-system")
    issues: list[str] = []

    if not isinstance(build_system, dict):
        return ["Missing [build-system] table."]

    requires = build_system.get("requires")
    backend = build_system.get("build-backend")

    if not isinstance(requires, list) or not requires:
        issues.append("build-system.requires must be a non-empty list.")
    elif not all(isinstance(item, str) and item.strip() for item in requires):
        issues.append("Every build requirement must be a non-empty string.")

    if not isinstance(backend, str) or not backend.strip():
        issues.append("build-system.build-backend must be a non-empty string.")

    return issues


problems = validate_build_system(PYPROJECT_TEXT)
print("ready" if not problems else problems)
```

## ⚠️ Common Mistakes

- Copying a backend value from an old tutorial without checking current official docs.
- Putting build backend requirements under runtime dependencies.
- Leaving `[build-system]` out and forcing tools to guess defaults.
- Thinking a backend choice automatically makes the package secure or professional.

## 💡 Reminder

Choose a backend deliberately, document it plainly, and keep the first build configuration small.

## 🧼 Clean-Code Lens

- Treat build configuration as production code because it controls how artifacts are made.
- Keep backend-specific options under the backend's documented `[tool.*]` namespace.
- Avoid dynamic behavior until the static version is understood.
- Review backend changes in pull requests with the same care as dependency changes.

## 🧪 Practice Tasks

1. Write a valid `[build-system]` table for a setuptools-backed learning package.
2. Explain why `setuptools >= 77.0.3` belongs in `build-system.requires`, not normal runtime dependencies.
3. Add a second validation message if `build-backend` does not contain a dot.
4. Compare the backend examples and name one tradeoff for each.

## ✅ Knowledge Check

1. What problem does `[build-system]` solve?
2. What is the difference between a build backend and the package being built?
3. Why should learners copy backend strings from official backend documentation?
4. What can go wrong if build requirements are confused with runtime dependencies?
5. Why is a minimal backend table better than a large copied configuration at this stage?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  INCLUDE: requires list, build-backend string
  USE: documented backend value
END

TASK 2
BEGIN
  COMPARE: build-time tool, runtime import
  WATCH: dependency meaning
END

TASK 3
BEGIN
  CHECK: backend string contains separator
  REPORT: warning, not publishing blocker alone
END

TASK 4
BEGIN
  CONSIDER: maturity, simplicity, modern workflow, options
  WATCH: no single universal winner
END
```

## 🔗 Resources

- [Python Packaging User Guide: Declaring the build backend](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#declaring-the-build-backend)
- [PyPA pyproject.toml specification: build-system table](https://packaging.python.org/en/latest/specifications/pyproject-toml/#declaring-build-system-dependencies-the-build-system-table)
- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)

## 🧭 Takeaways

- `[build-system]` tells build frontends which backend to use.
- Build requirements are not automatically runtime dependencies.
- Backend strings should come from current official documentation.
- A small validated build table is easier to maintain than a copied block nobody understands.

