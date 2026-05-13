# Project Dependencies And Version Bounds

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read `[project].dependencies` and `requires-python` from `pyproject.toml`.
- Explain what a version bound is trying to protect.
- Spot very loose, exact, missing, and suspicious dependency declarations.
- Build a local dependency metadata reviewer with `tomllib`.

## 🧠 Layman Explanation

Version bounds are like saying which replacement parts fit your machine. If you accept anything at all, a future part may not fit. If you accept only one exact part forever, upgrades become painful. Professional packaging tries to be clear about what is supported without pretending to know the future perfectly.

> Key mental model: version bounds should describe tested compatibility, not fear or guesswork.

In `pyproject.toml`, runtime dependencies live in the `[project]` table under `dependencies`. The Python version support range belongs in `requires-python`.

## 🌍 Why This Matters

When users install a package, packaging tools use dependency metadata to decide what else to install. If the metadata is wrong, users can receive incompatible packages, unnecessary packages, or confusing failures. In team work, unclear dependency bounds also make it harder to reproduce a release.

This lesson does not teach one universal version policy. Libraries and applications often make different choices. The professional habit is to make bounds intentional and backed by tests.

## 📚 Concept Walkthrough

| Metadata | Meaning | Review Question |
|---|---|---|
| `requires-python` | Python versions supported by the project | Does it match the course baseline and tests? |
| `dependencies` | Packages needed at runtime | Does each dependency have a real runtime purpose? |
| Lower bound | Minimum acceptable dependency version | Was this feature or bug fix actually needed? |
| Upper bound | Maximum acceptable dependency version | Is there evidence for this limit? |
| Exact pin | One exact version | Is this an application lock choice rather than library metadata? |
| Environment marker | Conditional dependency rule | Is the platform or version condition justified? |

## 💻 Code Example

This script writes a controlled `pyproject.toml`, reads it with the standard library, and reports basic dependency metadata concerns. It does not validate the full dependency-specifier grammar.

```python
from pathlib import Path
import tomllib


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"
dependencies = [
  "httpx>=0.27",
  "rich",
  "legacy-helper==1.2.0",
]
"""


def create_demo_pyproject(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")


def read_project(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8")).get("project", {})


def review_runtime_dependencies(project: dict) -> list[str]:
    findings: list[str] = []
    requires_python = project.get("requires-python")
    dependencies = project.get("dependencies", [])

    if not isinstance(requires_python, str) or not requires_python.strip():
        findings.append("missing requires-python")

    if not isinstance(dependencies, list):
        findings.append("dependencies must be a list")
        return findings

    for dependency in dependencies:
        if not isinstance(dependency, str):
            findings.append("dependency entry is not text")
            continue
        if "==" in dependency:
            findings.append(f"{dependency}: exact runtime pin needs justification")
        elif not any(operator in dependency for operator in (">=", "~=", ">", "<", "!=")):
            findings.append(f"{dependency}: no visible version bound")

    return findings


def main() -> None:
    pyproject_path = Path("generated/month08-runtime-dependencies/pyproject.toml")
    create_demo_pyproject(pyproject_path)
    project = read_project(pyproject_path)

    findings = review_runtime_dependencies(project)
    for finding in findings:
        print(finding)


if __name__ == "__main__":
    main()
```

This reviewer is intentionally small. It teaches review thinking before using specialized packaging parsers.

## ⚠️ Common Mistakes

- Forgetting `requires-python`, leaving users unsure which Python versions are supported.
- Treating exact pins in package metadata as the same thing as lock files.
- Adding upper bounds without a tested breakage or compatibility policy.
- Leaving every runtime dependency unbounded because it is faster during early development.
- Claiming a metadata check proves that all dependency combinations work.

## 💡 Reminder

Version bounds are promises about compatibility. Make them narrow enough to be honest and broad enough to be maintainable.

## 🧼 Clean-Code Lens

- Keep metadata reading separate from reporting.
- Treat `pyproject.toml` as data and parse it with `tomllib`, not manual string slicing.
- Keep full dependency grammar validation for packaging-aware tools.
- Record why a runtime dependency exists before arguing about its exact bounds.
- Do not include private package names, private indexes, or credentials in public metadata examples.

## 🧪 Practice Tasks

1. Add a dependency with a lower bound and explain why the lower bound exists.
2. Add a dependency with an environment marker and describe the condition in plain English.
3. Change the exact pin to a lower-bound style declaration and update the finding text.
4. Add a `dependency_purposes` dictionary and report runtime dependencies with missing purpose notes.
5. Write a short paragraph explaining when a lock file is more appropriate than an exact runtime pin.

## ✅ Knowledge Check

1. Where do runtime dependencies belong in `pyproject.toml`?
2. Why does `requires-python` matter to users and tools?
3. What risk can an exact runtime pin create for a reusable library?
4. Why is a missing version bound not automatically wrong, but still worth reviewing?
5. What does this script not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: [project], dependencies, runtime install metadata
END

QUESTION 2
BEGIN
  CONSIDER: supported interpreter versions, resolver choices, user expectations
END

QUESTION 3
BEGIN
  CONSIDER: upgrade friction, dependency conflicts, library versus application
END

QUESTION 4
BEGIN
  CONSIDER: compatibility policy, test evidence, package maturity
END

QUESTION 5
BEGIN
  CONSIDER: full grammar, live availability, security status, clean install, tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)

## 🧭 Takeaways

- Runtime dependencies should be visible, purposeful, and compatible with the supported Python range.
- Version bounds should reflect tested support, not habit.
- A simple local reviewer can catch review smells before deeper package tooling runs.

