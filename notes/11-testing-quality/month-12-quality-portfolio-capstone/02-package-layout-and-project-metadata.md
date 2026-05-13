# Package Layout And Project Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize the basic files of a small tested Python package.
- Explain why `src` layout helps separate importable code from tests.
- Read simple `pyproject.toml` metadata.
- Validate a fictional package file list without touching a real project.

## 🧠 Layman Explanation

A package layout is the shelf system for your project. If source code, tests, documentation, and configuration are mixed randomly, people waste time guessing where things belong.

The `src` layout puts importable code under `src/package_name/` and tests under `tests/`. That makes it harder to accidentally import loose files from the project root and easier to explain the project to tools and humans.

> Key mental model: a package layout should make the important boundaries visible.

## 🌍 Why This Matters

Portfolio projects are judged quickly. A reviewer may only spend a few minutes checking whether your project is structured professionally. Clear metadata and layout signal that you understand how Python projects become maintainable tools.

This lesson stays local and fictional. The code checks a list of file paths that you provide. It does not read your disk, install packages, publish anything, or contact a package index.

## 📚 Concept Walkthrough

| File Or Folder | Purpose | Quality Signal |
|---|---|---|
| `pyproject.toml` | Project metadata and tool configuration | Tools know how to build and check the project |
| `README.md` | Human project explanation | Reviewers understand purpose and commands |
| `src/support_tools/` | Importable package code | Source code has a clear home |
| `tests/` | Automated checks | Behavior is protected by repeatable tests |
| `.github/workflows/` | CI workflow files | Checks can run outside one laptop |

## 💻 Code Example

```python
from __future__ import annotations


REQUIRED_FILES = {
    "pyproject.toml",
    "README.md",
    "src/support_tools/__init__.py",
    "tests/test_receipts.py",
    ".github/workflows/quality.yml",
}


def normalize_project_paths(paths: list[str]) -> set[str]:
    cleaned: set[str] = set()
    for path in paths:
        normalized = path.strip().replace("\\", "/")
        if normalized and not normalized.startswith(("/", "../")):
            cleaned.add(normalized)
    return cleaned


def missing_package_files(paths: list[str]) -> list[str]:
    present = normalize_project_paths(paths)
    return sorted(REQUIRED_FILES - present)


def describe_layout(paths: list[str]) -> str:
    missing = missing_package_files(paths)
    if missing:
        return "Missing required files: " + ", ".join(missing)
    return "Package layout has the required portfolio files."


if __name__ == "__main__":
    sample_paths = [
        "pyproject.toml",
        "README.md",
        "src/support_tools/__init__.py",
        "tests/test_receipts.py",
        ".github/workflows/quality.yml",
    ]
    print(describe_layout(sample_paths))
```

A minimal `pyproject.toml` for a beginner portfolio package might look like this:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "support-tools-demo"
version = "0.1.0"
description = "Fictional support workflow helpers for a testing portfolio."
requires-python = ">=3.14"

[project.scripts]
support-tools-demo = "support_tools.cli:main"
```

## ⚠️ Common Mistakes

- Putting package code only in the project root.
- Forgetting `README.md`, so reviewers cannot run the checks.
- Adding metadata that claims support for Python versions you did not test.
- Keeping generated reports with private machine paths in the public tree.
- Treating packaging metadata as decoration instead of a tool contract.

## 💡 Reminder

Project metadata is a promise to tools and humans. Keep it boring, accurate, and easy to verify.

## 🧼 Clean-Code Lens

- Normalize path separators before comparing paths.
- Reject absolute or parent-directory paths in public layout checks.
- Keep required-file rules in one constant.
- Return plain messages that a beginner can act on.

## 🧪 Practice Tasks

1. Add `LICENSE` to `REQUIRED_FILES`.
2. Add `src/support_tools/cli.py` as a required file.
3. Write a test for Windows-style backslashes.
4. Change the output so it shows one missing file per line.
5. Explain why `requires-python = ">=3.14"` should match the tested version.

## ✅ Knowledge Check

1. Why can `src` layout reduce accidental imports from the project root?
2. What does `pyproject.toml` communicate to packaging tools?
3. Why should a portfolio README include local check commands?
4. Why does the example ignore absolute paths?
5. What is risky about claiming support for untested Python versions?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: module boundary, installed package, root confusion
END

CHECK 2
BEGIN
  KEYWORDS: build system, project name, version, Python requirement
END

CHECK 3
BEGIN
  KEYWORDS: repeatable, reviewer, local verification
END

CHECK 4
BEGIN
  KEYWORDS: privacy, portability, public report
END

CHECK 5
BEGIN
  KEYWORDS: false confidence, compatibility, test evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- A portfolio package needs source, tests, metadata, documentation, and CI plan files.
- `src` layout makes import boundaries easier to reason about.
- Metadata should match what the project actually supports.
- Public layout checks should avoid leaking private local paths.
