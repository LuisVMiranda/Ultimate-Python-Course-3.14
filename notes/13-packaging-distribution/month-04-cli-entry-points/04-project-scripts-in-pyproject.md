# project.scripts In pyproject.toml

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Add a basic `[project.scripts]` table for a console command.
- Explain the object-reference format `package.module:function`.
- Detect ambiguous legacy-style entry-point declarations.
- Review script metadata before building or installing a package.

## 🧠 Layman Explanation

`pyproject.toml` is the package's instruction sheet. The `[project.scripts]` section is the part that says, "When this project is installed, make these command names available."

> Key mental model: `[project.scripts]` names the public commands; your Python modules provide the callable functions behind them.

The entry-point target should usually point to a function that takes no required arguments and returns `None` or an integer. The wrapper created by installation tools handles process startup.

## 🌍 Why This Matters

Without `[project.scripts]`, users may need to know internal module paths. With it, they can run a stable command name. This is useful for internal company tools, open-source utilities, CI helpers, data-cleaning scripts, and portfolio projects.

The metadata must stay honest. A command that points to a missing module or an import-time side effect will fail after installation, even if the source tree looked fine.

## 📚 Concept Walkthrough

| Metadata Piece | Example | Meaning |
|---|---|---|
| Table | `[project.scripts]` | Console command declarations. |
| Command name | `ticket-report` | What the user types after installation. |
| Module path | `ticket_reporter.cli` | Importable Python module. |
| Object name | `main` | Callable found inside the module. |
| Ambiguous table | `[project.entry-points.console_scripts]` | Avoid when using `[project.scripts]`. |

## 💻 Code Example

This local reviewer checks a small package scaffold. It does not build, install, or publish the package.

```python
from __future__ import annotations

import re
import tomllib
from pathlib import Path


SAMPLE_PYPROJECT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "ticket-reporter"
version = "0.1.0"
requires-python = ">=3.14"

[project.scripts]
ticket-report = "ticket_reporter.cli:main"
"""

OBJECT_REFERENCE_RE = re.compile(r"^(?P<module>[A-Za-z_][A-Za-z0-9_.]*):(?P<object>[A-Za-z_][A-Za-z0-9_]*)$")


def write_sample_project(root: Path) -> Path:
    project_root = root / "ticket-reporter"
    package_root = project_root / "src" / "ticket_reporter"
    package_root.mkdir(parents=True, exist_ok=True)
    (project_root / "pyproject.toml").write_text(SAMPLE_PYPROJECT.strip() + "\n", encoding="utf-8")
    (package_root / "__init__.py").write_text('__version__ = "0.1.0"\n', encoding="utf-8")
    (package_root / "cli.py").write_text("def main() -> int:\n    return 0\n", encoding="utf-8")
    return project_root


def review_scripts(project_root: Path) -> list[str]:
    issues: list[str] = []
    with (project_root / "pyproject.toml").open("rb") as file:
        data = tomllib.load(file)

    project = data.get("project")
    if not isinstance(project, dict):
        return ["Missing [project] table."]

    scripts = project.get("scripts")
    if not isinstance(scripts, dict) or not scripts:
        return ["Missing [project.scripts] table."]

    entry_points = project.get("entry-points", {})
    if isinstance(entry_points, dict) and "console_scripts" in entry_points:
        issues.append("Use [project.scripts], not project.entry-points.console_scripts.")

    for command, target in scripts.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", str(command)):
            issues.append(f"Command name is not shell-friendly: {command}")
            continue

        match = OBJECT_REFERENCE_RE.fullmatch(str(target))
        if match is None:
            issues.append(f"Invalid script target for {command}: {target}")
            continue

        module_path = Path("src", *match.group("module").split(".")).with_suffix(".py")
        package_init = project_root / "src" / match.group("module").split(".")[0] / "__init__.py"
        if not (project_root / module_path).exists():
            issues.append(f"Missing module file for {command}: {module_path.as_posix()}")
        if not package_init.exists():
            issues.append(f"Missing package marker for {command}: {package_init.as_posix()}")

    return issues


def main() -> None:
    project_root = write_sample_project(Path("generated/month04-project-scripts"))
    issues = review_scripts(project_root)
    print("scripts: ok" if not issues else "scripts: needs fixes")
    for issue in issues:
        print(f"- {issue}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Using `[project.entry-points.console_scripts]` when `[project.scripts]` is the clearer modern table.
- Pointing a command to `package.cli` without the `:main` callable.
- Forgetting that a `src/` layout usually needs installation before normal imports work.
- Choosing command names that differ only by case.
- Putting credentials or private index URLs in packaging metadata.

## 💡 Reminder

`[project.scripts]` is a promise to future installers and users. Review the promise before building artifacts.

## 🧼 Clean-Code Lens

- Keep command names lowercase and descriptive.
- Put CLI startup code in a dedicated module such as `cli.py`.
- Make entry-point targets import-safe.
- Validate metadata without importing untrusted project code.

## 🧪 Practice Tasks

1. Add a second command named `ticket-validate`.
2. Modify the reviewer to reject command names that differ only by case.
3. Add a check that the target object is named `main` or `cli`.
4. Explain why the reviewer checks files but does not install the project.

## ✅ Knowledge Check

1. What table should declare a normal console command?
2. What does `ticket_reporter.cli:main` mean?
3. Why should the reviewer avoid importing the target module?
4. What problem can case-only command differences cause?
5. Why should publishing credentials never appear in `pyproject.toml`?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: project.scripts key
  TARGET: package cli callable
END

TASK 2
BEGIN
  NORMALIZE: command lower case
  COMPARE: duplicates after normalization
END

TASK 3
BEGIN
  PARSE: object reference
  CHECK: object name in allowed set
END

TASK 4
BEGIN
  EXPLAIN: metadata review is safe and local
  AVOID: environment mutation, network, credentials
END
```

## 🔗 Resources

- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [PyPA pyproject.toml specification: Entry points](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points)
- [PyPA Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- `[project.scripts]` maps installed command names to Python callables.
- Entry-point targets should be import-safe and specific.
- Metadata can be reviewed without installing or publishing.
- Clear script metadata prepares the package for later wheel and release lessons.

