# Pyproject Version And Source Of Truth

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Locate the project version in `pyproject.toml`.
- Explain why one version source is easier to maintain than scattered copies.
- Compare metadata version text with package code safely.
- Detect simple version drift in local project files.

## 🧠 Layman Explanation

Imagine a store with three price tags for the same item. One says $10, one says $12, and one says "ask manager." Customers will not know what to trust. A project has the same problem when `pyproject.toml`, package code, artifact names, and changelog entries all say different versions.

> Key mental model: choose one version source, then make every other version reference prove it agrees.

For beginner packages, a static `version = "0.6.0"` in `pyproject.toml` is usually easiest to understand. Later, advanced tools can derive versions dynamically, but dynamic versioning should be a deliberate workflow choice.

## 🌍 Why This Matters

Version drift causes broken support notes, confusing artifacts, and incorrect dependency ranges. If the wheel says `0.6.0` but the changelog announces `0.7.0`, teammates cannot tell which release actually shipped.

Professional packaging workflows often check version alignment before building or publishing. This lesson builds a small local checker that reads files and reports mismatches without installing, building, uploading, or contacting a package index.

## 📚 Concept Walkthrough

| File Or Signal | What It Says | Risk If It Drifts |
|---|---|---|
| `pyproject.toml` | Package metadata version | Build artifact receives the wrong version |
| `src/package/__init__.py` | Runtime-visible package version | Users report a different version than metadata |
| `CHANGELOG.md` | Human release history | Release notes describe the wrong release |
| Artifact filename | Built output version | Installers and humans see inconsistent labels |
| Git tag | Repository release marker | Source snapshot may not match published artifact |

## 💻 Code Example

This example reads a small project layout and compares the version in `pyproject.toml` with a package `__version__` string. It uses only local files.

```python
from dataclasses import dataclass
from pathlib import Path
import re
import tomllib


INIT_VERSION_PATTERN = re.compile(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]", re.MULTILINE)


@dataclass(frozen=True)
class VersionSources:
    metadata_version: str
    package_version: str | None
    issues: tuple[str, ...]


def read_pyproject_version(path: Path) -> str:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    version = project.get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("pyproject.toml must contain a non-empty [project] version")
    return version


def read_init_version(path: Path) -> str | None:
    if not path.exists():
        return None
    match = INIT_VERSION_PATTERN.search(path.read_text(encoding="utf-8"))
    if not match:
        return None
    return match.group(1)


def compare_version_sources(project_root: Path, package_name: str) -> VersionSources:
    metadata_version = read_pyproject_version(project_root / "pyproject.toml")
    init_path = project_root / "src" / package_name / "__init__.py"
    package_version = read_init_version(init_path)
    issues: list[str] = []

    if package_version is None:
        issues.append("Package __version__ was not found")
    elif package_version != metadata_version:
        issues.append("Package __version__ does not match pyproject.toml")

    return VersionSources(
        metadata_version=metadata_version,
        package_version=package_version,
        issues=tuple(issues),
    )


if __name__ == "__main__":
    root = Path("generated/month06-version-source-demo")
    package_dir = root / "src" / "ledger_tools"
    package_dir.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\nname = 'ledger-tools'\nversion = '0.6.0'\n",
        encoding="utf-8",
    )
    (package_dir / "__init__.py").write_text("__version__ = '0.6.0'\n", encoding="utf-8")
    print(compare_version_sources(root, "ledger_tools"))
```

The example writes a generated practice project so the checker can run safely. In a real project, you would point it at the package you are preparing to release.

## ⚠️ Common Mistakes

- Updating `__version__` but forgetting `pyproject.toml`.
- Updating the changelog for the next release before changing metadata.
- Using dynamic versioning without documenting where the version comes from.
- Letting generated demo files live beside real source files.
- Treating the checker as proof that the package builds or installs correctly.

## 💡 Reminder

A version source-of-truth decision is a maintenance decision. Pick the simplest one that the whole team can explain.

## 🧼 Clean-Code Lens

- Keep file-reading functions separate from comparison logic.
- Raise clear errors for missing required metadata.
- Return issue lists so release review can show every mismatch.
- Keep generated practice files inside a predictable folder.
- Do not scan private directories or package indexes as part of local version checks.

## 🧪 Practice Tasks

1. Change the generated `__version__` to `0.6.1` and predict the issue.
2. Add a check that the package directory exists before reading `__init__.py`.
3. Write a short team rule that explains where the version should be changed first.
4. Add a field named `source_of_truth` to the returned dataclass.

## ✅ Knowledge Check

1. Why is a single version source easier to maintain?
2. What does `pyproject.toml` contribute to package versioning?
3. Why might a package `__version__` drift from metadata?
4. Why does this checker avoid package installation?
5. What should happen before publishing if versions disagree?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: fewer edits, less drift, clearer review
END

QUESTION 2
BEGIN
  CONSIDER: project metadata, build input, artifact version
END

QUESTION 3
BEGIN
  CONSIDER: duplicate strings, manual update, missing checklist
END

QUESTION 4
BEGIN
  CONSIDER: local static check, no side effects, separate install gate
END

QUESTION 5
BEGIN
  CONSIDER: stop release, align sources, rerun checks
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- `pyproject.toml` is a central version signal for built packages.
- Duplicate version strings must be checked because they can drift.
- Version alignment is necessary, but it is not a substitute for build and install testing.

