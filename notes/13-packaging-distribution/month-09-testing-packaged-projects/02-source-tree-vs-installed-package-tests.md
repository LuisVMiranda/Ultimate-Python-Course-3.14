# Source-Tree Versus Installed-Package Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how source-tree imports can differ from installed-package imports.
- Describe why `src/` layout helps reveal missing installation steps.
- Detect simple source-tree shadowing risks from local evidence.
- Keep installed-package test instructions local, explicit, and safe.

## 🧠 Layman Explanation

Imagine testing a tool while it is still spread across your workbench. Everything is nearby, so missing packaging steps may not matter yet. Installed-package testing puts the tool into its box, moves it to a clean table, and checks whether it still works there.

> Key mental model: a package should pass tests when used like a user receives it, not only when used beside its source files.

Python's import behavior makes this important. When you run commands from a project folder, the current location can appear on the import path. That can accidentally import local files even when the installed package would not contain them.

## 🌍 Why This Matters

Release failures often happen because tests ran from the repository root. A missing `__init__.py`, excluded package data file, wrong package discovery configuration, or undocumented import name may not show up until someone installs the distribution elsewhere.

This lesson does not perform a real install. It teaches the review logic that helps learners understand why later workflows use clean environments, `src/` layout, and explicit installed-package checks.

## 📚 Concept Walkthrough

| Situation | What It Can Prove | What It Cannot Prove |
|---|---|---|
| Running tests from repository root | Development code behavior | Installed package contents |
| Running tests against `src/` without installation | Some import and unit behavior | That distribution metadata includes the package |
| Running clean installed-package tests | User-like import behavior | That publishing credentials are safe |
| Inspecting package layout | Packaging risk areas | Runtime behavior on every platform |

The `src/` layout puts importable package code under `src/`. This often forces developers to install the project, even in editable mode, before importing it as users would. That extra step can reveal packaging mistakes earlier.

## 💻 Code Example

This example reviews a simplified path list and reports whether the repository root appears before the installed package location. It models the risk without importing or installing anything.

```python
from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class ImportPathEvidence:
    import_package: str
    repository_root: PurePosixPath
    package_source_path: PurePosixPath
    observed_path_order: tuple[PurePosixPath, ...]


def review_import_shadowing(evidence: ImportPathEvidence) -> list[str]:
    issues: list[str] = []

    try:
        root_index = evidence.observed_path_order.index(evidence.repository_root)
    except ValueError:
        root_index = -1

    try:
        package_index = evidence.observed_path_order.index(evidence.package_source_path)
    except ValueError:
        package_index = -1

    if root_index == -1:
        issues.append("Repository root was not recorded in path evidence")

    if package_index == -1:
        issues.append("Package source path was not recorded in path evidence")

    if root_index != -1 and package_index != -1 and root_index < package_index:
        issues.append(f"{evidence.import_package} may be shadowed by repository-root imports")

    if "src" not in evidence.package_source_path.parts:
        issues.append("Package source path does not look like src layout")

    return issues


if __name__ == "__main__":
    demo = ImportPathEvidence(
        import_package="ledger_tools",
        repository_root=PurePosixPath("demo_project"),
        package_source_path=PurePosixPath("demo_project/src/ledger_tools"),
        observed_path_order=(
            PurePosixPath("demo_project"),
            PurePosixPath("demo_project/src/ledger_tools"),
        ),
    )

    for issue in review_import_shadowing(demo):
        print(issue)
```

The example reports a shadowing risk because the repository root appears first. In a real workflow, a clean installed-package test would run away from the source tree and prove imports come from the installed distribution.

## ⚠️ Common Mistakes

- Running installed-package tests from the project root and calling them clean.
- Adding the package directory to `PYTHONPATH` to make tests pass.
- Believing `src/` layout automatically fixes metadata mistakes.
- Testing only one import path and ignoring package data files.
- Forgetting that Windows and POSIX paths look different in real automation.

## 💡 Reminder

Installed-package tests should reduce illusions. If the test setup manually points Python at the source tree, it is no longer user-like evidence.

## 🧼 Clean-Code Lens

- Store path evidence as data before reviewing it.
- Use `pathlib` path objects instead of fragile string slicing.
- Report all risks rather than stopping at the first path issue.
- Keep real installation commands outside beginner code examples.
- Document exactly what the evidence proves and what remains untested.

## 🧪 Practice Tasks

1. Change the observed path order so the package source path appears first.
2. Create evidence for a flat layout and predict the findings.
3. Write three rules for a clean installed-package test environment.
4. Explain why editing `PYTHONPATH` can create false confidence.
5. List one package-data problem this path review would not catch.

## ✅ Knowledge Check

1. What is the main risk of testing only from the repository root?
2. Why can `src/` layout make packaging mistakes easier to notice?
3. What does the example mean by "shadowing"?
4. Why does this lesson avoid executing install commands?
5. What deeper test should follow this path review?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: local module loading, missing installed files, false confidence
END

QUESTION 2
BEGIN
  CONSIDER: requires installation, separates source root, reveals discovery mistakes
END

QUESTION 3
BEGIN
  CONSIDER: earlier sys.path entry, repository copy, installed copy hidden
END

QUESTION 4
BEGIN
  CONSIDER: beginner safety, no environment mutation, no package-index calls
END

QUESTION 5
BEGIN
  CONSIDER: clean environment, installed package, package loading and CLI behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: sys path initialization](https://docs.python.org/3.14/library/sys_path_init.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Python Packaging User Guide: Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Source-tree imports can hide package installation problems.
- `src/` layout is a useful design pressure, not a magic guarantee.
- Clean installed-package testing should happen away from the repository root.
