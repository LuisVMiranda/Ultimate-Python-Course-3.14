# 02 - Project Structure, Configuration, and Data Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Sketch a maintainable layout for a defensive automation project.
- Separate configuration from collection and reporting logic.
- Use data classes to represent plans, evidence, and findings.
- Validate source and report roots before file operations.
- Explain why project structure matters to portfolio reviewers.

## 🧠 Layman Explanation

A portfolio project should look like a tidy workshop. The tools, plans, test fixtures, reports, and instructions each need their own place.

If everything lives in one messy script, reviewers have to guess what is safe, what is test data, and what is real behavior.

> Mental model: project structure is a map that helps reviewers trust the code before they run it.

## 🌍 Why This Matters

Professional security tools are reviewed by teammates. A clear layout helps a reviewer find the CLI, the core logic, the tests, and the sample data. It also keeps learners from mixing secrets, generated reports, and source code.

This lesson uses package-style thinking without requiring publishing to PyPI.

## 📚 Concept Walkthrough

| Area | Suggested Folder | Purpose |
|---|---|---|
| Source code | `src/defensive_capstone/` | Reusable project logic |
| Tests | `tests/` | Deterministic verification |
| Fixtures | `fixtures/` | Fictional local examples |
| Reports | `reports/` | Generated output |
| Docs | `README.md` | Portfolio explanation |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectConfig:
    project_root: Path
    source_root: Path
    report_root: Path
    allowed_suffixes: tuple[str, ...]
    max_file_bytes: int


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path must stay inside the approved root")
    return resolved_candidate


def build_config(project_root: Path) -> ProjectConfig:
    root = project_root.resolve()
    return ProjectConfig(
        project_root=root,
        source_root=ensure_inside(root, root / "fixtures"),
        report_root=ensure_inside(root, root / "reports"),
        allowed_suffixes=(".txt", ".log", ".json"),
        max_file_bytes=20_000,
    )


def describe_layout(config: ProjectConfig) -> list[str]:
    folders = {
        "source package": config.project_root / "src" / "defensive_capstone",
        "tests": config.project_root / "tests",
        "fixtures": config.source_root,
        "reports": config.report_root,
    }
    return [f"{label}: {path}" for label, path in folders.items()]


if __name__ == "__main__":
    config = build_config(Path.cwd() / ".verification-temp" / "month12-layout-demo")
    for line in describe_layout(config):
        print(line)
```

The important security habit is not the folder names alone. It is validating that generated paths stay inside the intended project root.

## ⚠️ Common Mistakes

- Writing generated reports beside source files.
- Putting real credentials in fixtures.
- Letting a config file choose any path on the machine.
- Mixing CLI parsing with business logic.
- Creating a package layout without tests.

## 💡 Reminder

Your project layout should make the safe path obvious and the unsafe path hard.

## 🧼 Clean-Code Lens

- Keep config objects immutable when possible.
- Pass `Path` objects into functions instead of using hidden globals.
- Validate path boundaries at the edge.
- Keep suffix and size limits near configuration.
- Name folders for their purpose, not for temporary convenience.

## 🧪 Practice Tasks

1. Add an `artifact_root` field for screenshots or diagrams.
2. Add `.csv` to `allowed_suffixes`.
3. Write a function that prints a tree-like layout preview.
4. Add a validation rule for `max_file_bytes`.
5. Explain which folders should be excluded from version control.

## ✅ Knowledge Check

1. Why does the example use `ensure_inside`?
2. Why should fixtures be separate from reports?
3. What does `max_file_bytes` protect against?
4. Why are data classes useful for configuration?
5. What should a reviewer find in `tests/`?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: path traversal, approved root, safe writes
END

QUESTION 2
BEGIN
  CONSIDER: input versus output, reproducibility, no overwrite confusion
END

QUESTION 3
BEGIN
  CONSIDER: bounded reads, performance, accidental large files
END

QUESTION 4
BEGIN
  CONSIDER: named fields, validation, easier tests
END

QUESTION 5
BEGIN
  CONSIDER: deterministic fixtures, guardrail tests, report checks
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Structure communicates safety.
- Config should be explicit and validated.
- Path boundaries are security controls.
- Portfolio projects need tests and fixtures, not only scripts.

