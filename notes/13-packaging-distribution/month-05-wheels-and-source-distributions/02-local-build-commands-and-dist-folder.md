# Local Build Commands And The Dist Folder

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a local build command is expected to produce.
- Describe the role of the `dist/` folder.
- Read a `pyproject.toml` file and find build-system metadata.
- Keep build instructions separate from publishing credentials.

## 🧠 Layman Explanation

A build command is like asking a print shop to produce a sealed copy of your project for delivery. Your source files are still the original design files. The `dist/` folder is the pickup counter where the finished packages appear.

> Key mental model: `dist/` is an output folder; it should be inspected, cleaned, and regenerated, not hand-edited.

This lesson discusses commands as documented workflow steps. The Python code example only reviews local project files and does not install build tools or contact a package index.

## 🌍 Why This Matters

Real package release work often happens in continuous integration. A release job may create artifacts, store them, test them, then publish them only after approval. If you understand the local shape first, CI becomes easier to reason about later.

## 📚 Concept Walkthrough

| Item | Meaning | Practical Rule |
|---|---|---|
| `pyproject.toml` | Packaging configuration file | Review before building |
| Build frontend | Tool that asks the backend to build artifacts | Example command: `python -m build` |
| Build backend | Tool that knows how to build your project | Declared in `[build-system]` |
| `dist/` | Default artifact output folder | Regenerate instead of editing by hand |
| Publishing token | Credential used to upload artifacts | Never store in artifacts or lessons |

## 💻 Code Example

This reviewer checks whether a local `pyproject.toml` has the minimum build-system shape expected before a build. It does not run the build.

```python
from pathlib import Path
import tomllib


def load_toml(path: Path) -> dict:
    with path.open("rb") as file:
        return tomllib.load(file)


def review_build_system(project_root: Path) -> list[str]:
    pyproject = project_root / "pyproject.toml"
    if not pyproject.exists():
        return ["Missing pyproject.toml"]

    data = load_toml(pyproject)
    build_system = data.get("build-system", {})
    messages: list[str] = []

    requires = build_system.get("requires")
    backend = build_system.get("build-backend")

    if not isinstance(requires, list) or not requires:
        messages.append("Missing build-system.requires list")

    if not isinstance(backend, str) or not backend.strip():
        messages.append("Missing build-system.build-backend")

    return messages or ["Build-system table is ready for a local build"]


def write_demo_project(root: Path) -> Path:
    project = root / "generated" / "month05-build-review"
    project.mkdir(parents=True, exist_ok=True)
    (project / "pyproject.toml").write_text(
        "\n".join(
            [
                "[build-system]",
                'requires = ["setuptools>=77"]',
                'build-backend = "setuptools.build_meta"',
                "",
                "[project]",
                'name = "release-reviewer-demo"',
                'version = "0.1.0"',
            ]
        ),
        encoding="utf-8",
    )
    return project


if __name__ == "__main__":
    demo = write_demo_project(Path.cwd())
    for message in review_build_system(demo):
        print(message)
```

Documented local commands you will see in professional workflows:

```text
python -m build --sdist
python -m build --wheel
python -m build
```

These commands require the `build` package to be installed in the active environment. Keep that installation step explicit in project documentation instead of hiding it inside lesson code.

## ⚠️ Common Mistakes

- Committing stale `dist/` artifacts by accident.
- Assuming `dist/` contents are fresh without checking timestamps or rebuilding.
- Mixing build commands with upload commands too early.
- Storing publishing tokens in `pyproject.toml`, README files, or scripts.
- Treating one successful local build as proof that installation has been tested.

## 💡 Reminder

Build first, inspect next, install-test after that, and publish only when the release path is intentionally configured.

## 🧼 Clean-Code Lens

- Keep build review checks read-only where possible.
- Use `tomllib` for TOML parsing instead of string searching.
- Report specific missing fields.
- Keep credential handling outside package metadata.
- Make generated demo paths obvious and disposable.

## 🧪 Practice Tasks

1. Modify the demo TOML so `build-backend` is missing, then predict the review output.
2. Add a check that the `[project]` table has both `name` and `version`.
3. Write a short build checklist that separates build, inspect, install-test, and publish.
4. Explain why `dist/` should usually be regenerated instead of edited.

## ✅ Knowledge Check

1. What is the purpose of the `dist/` folder?
2. Which `pyproject.toml` table declares the build backend?
3. Why should build commands and upload commands be treated as separate workflow steps?
4. Why is `tomllib` safer than ad hoc string matching for this example?
5. What credential should never be placed in project metadata?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: output artifacts, wheel, sdist, regenerated files
END

QUESTION 2
BEGIN
  CONSIDER: build-system, requires, build-backend
END

QUESTION 3
BEGIN
  CONSIDER: review gate, credentials, rollback, human approval
END

QUESTION 4
BEGIN
  CONSIDER: TOML structure, types, exact keys, fewer false matches
END

QUESTION 5
BEGIN
  CONSIDER: token, password, private index credential
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: The packaging flow](https://packaging.python.org/en/latest/flow/)
- [Python Packaging User Guide: Packaging and distributing projects](https://packaging.python.org/en/latest/guides/distributing-packages-using-setuptools/)

## 🧭 Takeaways

- A local build creates artifacts; it does not prove those artifacts are correct.
- The `dist/` folder is output, not source.
- Keep publishing credentials completely separate from package contents.

