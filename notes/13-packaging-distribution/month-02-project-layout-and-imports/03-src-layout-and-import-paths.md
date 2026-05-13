# Src Layout And Import Paths

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain `src/` layout in beginner-friendly language.
- Describe why the current working directory affects imports.
- Compare `src/` layout with flat layout.
- Detect root-level Python files that may hide packaging problems.
- Keep import demos local, reversible, and safe.

## 🧠 Layman Explanation

`src/` layout is like putting the product behind the counter instead of leaving it on the front desk. Someone has to intentionally reach for the product, usually through an install step later. That extra friction catches mistakes earlier.

> Key mental model: `src/` layout makes accidental success less likely, which makes real packaging failures easier to find.

## 🌍 Why This Matters

Python includes the script's directory or current directory early in the import search path. That is convenient for small scripts, but it can hide problems in package projects. A flat layout may import the local in-development copy even when the installed package would behave differently.

| Layout | Shape | Benefit | Tradeoff |
|---|---|---|---|
| Flat layout | `package_name/` at project root | Simple for tiny projects | Easier to import accidental local files |
| `src/` layout | `src/package_name/` | Better packaging discipline | Usually needs an install step for normal development |
| One-file script | `tool.py` | Fastest to start | Not a package boundary |
| Mixed layout | Many root `.py` files plus package | Flexible at first | Hard to reason about later |

## 📚 Concept Walkthrough

The Python Packaging User Guide explains that `src/` layout moves importable code into a subdirectory, usually named `src/`. This helps prevent accidentally using the in-development copy just because the current working directory is on the import path.

For this course, use `src/` layout when the project is meant to become a reusable package:

```text
project-root/
  README.md
  src/
    text_cleaner/
      __init__.py
      cleanup.py
  tests/
```

Avoid teaching beginners to permanently modify `PYTHONPATH` as a workaround. Later months will introduce editable installs and build metadata. For now, use controlled demos and tests that clean up after themselves.

## 💻 Code Example: Checking Src Layout Risk

This example detects two common risks: missing package source under `src/`, and root-level `.py` files that may mask import problems.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path("generated/month02-package-layout/src-layout-demo")


@dataclass(frozen=True)
class SrcLayoutReport:
    package_name: str
    has_src_package: bool
    root_python_files: tuple[str, ...]

    @property
    def needs_attention(self) -> bool:
        return not self.has_src_package or bool(self.root_python_files)


def create_demo_project() -> Path:
    package_dir = PROJECT_ROOT / "src" / "invoice_tools"
    package_dir.mkdir(parents=True, exist_ok=True)
    (package_dir / "__init__.py").write_text('"""Invoice utility package."""\n', encoding="utf-8")
    (package_dir / "totals.py").write_text("def add_tax(cents: int) -> int:\n    return int(cents * 1.1)\n", encoding="utf-8")
    (PROJECT_ROOT / "scratch.py").write_text("# This root-level file should not become package logic.\n", encoding="utf-8")
    return PROJECT_ROOT


def inspect_src_layout(project_root: Path, package_name: str) -> SrcLayoutReport:
    src_package = project_root / "src" / package_name
    root_python_files = tuple(sorted(path.name for path in project_root.glob("*.py")))
    return SrcLayoutReport(
        package_name=package_name,
        has_src_package=(src_package / "__init__.py").exists(),
        root_python_files=root_python_files,
    )


def explain_report(report: SrcLayoutReport) -> list[str]:
    messages: list[str] = []
    if not report.has_src_package:
        messages.append(f"Missing src/{report.package_name}/__init__.py")
    if report.root_python_files:
        messages.append(f"Review root-level Python files: {', '.join(report.root_python_files)}")
    if not messages:
        messages.append("Layout is ready for the next packaging step.")
    return messages


def main() -> None:
    project_root = create_demo_project()
    report = inspect_src_layout(project_root, "invoice_tools")
    for message in explain_report(report):
        print(message)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating `src/` as a magic fix instead of understanding import paths.
- Adding permanent `sys.path` hacks to application code.
- Keeping important modules at the root after adopting `src/`.
- Forgetting that tests should exercise the package interface, not private file locations.
- Assuming an import works the same before and after installation.

## 💡 Reminder

`src/` layout is useful because it makes some mistakes visible earlier. It is not a replacement for tests or packaging metadata.

## 🧼 Clean-Code Lens

- Keep package code under `src/package_name/`.
- Keep scripts, notes, and generated files out of package source.
- Use temporary path changes only in controlled teaching demos.
- Prefer future editable installs over global import-path tweaks.
- Review root-level Python files before packaging.

## 🧪 Practice Tasks

1. Remove `scratch.py` from the demo and predict how the report changes.
2. Add a `tests/` folder check to the report.
3. Add a warning when `src/` exists but the package name is missing.
4. Explain when a flat layout might still be acceptable.
5. Write a short note explaining why `PYTHONPATH` is risky for beginners.

## ✅ Knowledge Check

1. What does `src/` layout move away from the project root?
2. Why can the current working directory hide packaging mistakes?
3. What is one tradeoff of `src/` layout?
4. Why should application code avoid permanent `sys.path` changes?
5. What does the demo's `scratch.py` warning represent?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: package source code, current directory on load path, install step, global path mutation, root-file risk
  WATCH: src layout improves discipline but still needs tests
END

PRACTICE
BEGIN
  CHECK: report messages, tests folder, package-name rule, small flat project tradeoff, PYTHONPATH warning
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Module search path](https://docs.python.org/3.14/tutorial/modules.html#the-module-search-path)
- [Official Python 3.14 documentation: The import system](https://docs.python.org/3.14/reference/import.html)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Python import behavior depends partly on search paths.
- `src/` layout reduces accidental imports from the project root.
- Root-level Python files deserve review in package-shaped projects.
- Avoid permanent path hacks in beginner package code.
- Layout choices should support future testing, builds, and installs.
