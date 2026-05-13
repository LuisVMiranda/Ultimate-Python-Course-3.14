# Installable Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a package-ready desktop utility skeleton.
- Include `pyproject.toml` with a GUI entry point.
- Keep app logic, GUI launch, resources, and tests separated.
- Run deterministic headless smoke checks before any manual GUI launch.
- Explain next steps toward a wheel, zipapp, or platform-specific executable.

## 🧠 Layman Explanation

This capstone builds the box and the tool together. The utility is a small checklist app, but the main lesson is how the project is organized for installation. The app has package metadata, importable code, a resource file, a GUI launcher target, and smoke tests.

The capstone does not upload anything to PyPI and does not freeze an executable. Those are later distribution choices. Here, you prove the project is ready for that conversation.

> Key mental model: an installable desktop utility is a project with a clear launcher, not just a script with a window.

## 🌍 Why This Matters

Portfolio desktop projects become stronger when they show professional handoff thinking. A reviewer can inspect the package metadata, run smoke checks, and see that the GUI path is intentional. This is more convincing than a screenshot alone.

| Capstone Part | Professional Signal |
|---|---|
| `pyproject.toml` | The app has install metadata |
| `src/deskcheck/` | Code is importable as a package |
| `resources/default_checklist.txt` | Bundled app data is separated from user data |
| `main(argv)` | Startup is testable |
| `--check` | Headless smoke checks work |
| `--show` | GUI launch is explicit |

## 📚 Concept Walkthrough

The capstone script writes a realistic project skeleton into a generated folder. That keeps the lesson self-contained while showing the files a learner would maintain in a real project.

| File | Purpose |
|---|---|
| `pyproject.toml` | Defines metadata and GUI script |
| `README.md` | Explains the utility and launch modes |
| `src/deskcheck/__init__.py` | Exposes version metadata |
| `src/deskcheck/app.py` | Contains core, checks, and optional Tkinter shell |
| `src/deskcheck/resources/default_checklist.txt` | Bundled starter checklist |
| `tests/test_smoke.py` | Documents the expected smoke checks |

## 💻 Code Example: Complete Capstone

Save this as `package_ready_checklist.py`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
import tempfile
import textwrap
import tomllib
import unittest


PROJECT_NAME = "deskcheck"
VERSION = "0.1.0"


PYPROJECT = """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "deskcheck"
version = "0.1.0"
description = "A package-ready desktop checklist utility"
requires-python = ">=3.14"
dependencies = []

[project.gui-scripts]
deskcheck = "deskcheck.app:main"
"""


APP_SOURCE = '''
from __future__ import annotations

import argparse
from dataclasses import dataclass
from importlib import resources
from pathlib import Path


@dataclass(frozen=True)
class ChecklistItem:
    title: str
    done: bool = False


def parse_default_items(text: str) -> list[ChecklistItem]:
    items: list[ChecklistItem] = []
    for line in text.splitlines():
        title = line.strip("- ").strip()
        if title:
            items.append(ChecklistItem(title=title))
    return items


def default_checklist_text() -> str:
    resource = resources.files("deskcheck.resources").joinpath("default_checklist.txt")
    return resource.read_text(encoding="utf-8")


def summarize_items(items: list[ChecklistItem]) -> str:
    done_count = sum(1 for item in items if item.done)
    return f"{done_count}/{len(items)} complete"


def run_checks() -> int:
    items = parse_default_items(default_checklist_text())
    if len(items) < 3:
        print("Default checklist needs at least three items.")
        return 1
    print(f"Loaded {len(items)} package resource items.")
    print(summarize_items(items))
    return 0


def show_gui() -> int:
    import tkinter as tk
    from tkinter import ttk

    items = parse_default_items(default_checklist_text())
    root = tk.Tk()
    root.title("DeskCheck")
    status = tk.StringVar(value=summarize_items(items))
    checks: list[tk.BooleanVar] = []

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")
    root.columnconfigure(0, weight=1)

    def refresh_status() -> None:
        updated = [
            ChecklistItem(item.title, checks[index].get())
            for index, item in enumerate(items)
        ]
        status.set(summarize_items(updated))

    for index, item in enumerate(items):
        variable = tk.BooleanVar(value=item.done)
        checks.append(variable)
        ttk.Checkbutton(
            frame,
            text=item.title,
            variable=variable,
            command=refresh_status,
        ).grid(row=index, column=0, sticky="w", pady=3)

    ttk.Label(frame, textvariable=status).grid(row=len(items), column=0, sticky="w", pady=(8, 0))
    root.mainloop()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DeskCheck desktop checklist utility")
    parser.add_argument("--check", action="store_true", help="run package smoke checks")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.show:
        return show_gui()
    return run_checks()


if __name__ == "__main__":
    raise SystemExit(main())
'''


TEST_SOURCE = '''
from deskcheck.app import parse_default_items, summarize_items


def test_default_item_parser_keeps_titles():
    items = parse_default_items("- Review metadata\\n- Run smoke checks\\n")
    assert [item.title for item in items] == ["Review metadata", "Run smoke checks"]


def test_summary_counts_done_items():
    items = parse_default_items("- A\\n- B\\n")
    updated = [items[0].__class__(items[0].title, True), items[1]]
    assert summarize_items(updated) == "1/2 complete"
'''


README = """
# DeskCheck

DeskCheck is a small package-ready Tkinter checklist utility for packaging practice.

Run headless checks:

    python -m deskcheck.app --check

Open the GUI intentionally:

    python -m deskcheck.app --show
"""


DEFAULT_RESOURCE = """
- Review package metadata
- Run headless smoke checks
- Confirm GUI launch is explicit
- Keep private user data out of releases
"""


@dataclass(frozen=True)
class GeneratedProject:
    root: Path
    files: tuple[Path, ...]


def write_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = textwrap.dedent(text).strip() + "\n"
    path.write_text(cleaned, encoding="utf-8")
    return path


def create_project(root: Path) -> GeneratedProject:
    if root.exists():
        shutil.rmtree(root)
    files = (
        write_file(root / "pyproject.toml", PYPROJECT),
        write_file(root / "README.md", README),
        write_file(root / "src" / PROJECT_NAME / "__init__.py", f'__version__ = "{VERSION}"\n'),
        write_file(root / "src" / PROJECT_NAME / "app.py", APP_SOURCE),
        write_file(root / "src" / PROJECT_NAME / "resources" / "__init__.py", ""),
        write_file(root / "src" / PROJECT_NAME / "resources" / "default_checklist.txt", DEFAULT_RESOURCE),
        write_file(root / "tests" / "test_smoke.py", TEST_SOURCE),
    )
    return GeneratedProject(root=root, files=files)


def load_pyproject(root: Path) -> dict[str, object]:
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def validate_generated_project(project: GeneratedProject) -> list[str]:
    errors: list[str] = []
    required = (
        "pyproject.toml",
        "README.md",
        "src/deskcheck/__init__.py",
        "src/deskcheck/app.py",
        "src/deskcheck/resources/default_checklist.txt",
        "tests/test_smoke.py",
    )
    for relative in required:
        if not (project.root / relative).exists():
            errors.append(f"Missing {relative}.")

    metadata = load_pyproject(project.root)
    project_table = metadata.get("project")
    if not isinstance(project_table, dict):
        errors.append("Missing [project] metadata.")
        return errors

    if project_table.get("requires-python") != ">=3.14":
        errors.append("Project must declare Python 3.14 support.")
    gui_scripts = project_table.get("gui-scripts")
    if not isinstance(gui_scripts, dict) or gui_scripts.get("deskcheck") != "deskcheck.app:main":
        errors.append("Missing deskcheck GUI script target.")
    return errors


def list_generated_files(project: GeneratedProject) -> list[str]:
    return sorted(
        str(path.relative_to(project.root)).replace("\\", "/")
        for path in project.root.rglob("*")
        if path.is_file()
    )


def run_demo() -> None:
    output_root = Path(".generated-desktop-package") / "deskcheck"
    project = create_project(output_root)
    errors = validate_generated_project(project)
    if errors:
        print("Project needs fixes:")
        for error in errors:
            print(f"- {error}")
        return

    print(f"Generated {PROJECT_NAME} {VERSION} at {output_root}")
    for file_name in list_generated_files(project):
        print(f"- {file_name}")


class PackageReadyChecklistTests(unittest.TestCase):
    def test_project_contains_required_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            self.assertFalse(validate_generated_project(project))

    def test_pyproject_declares_gui_script(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            metadata = load_pyproject(project.root)
            project_table = metadata["project"]
            self.assertEqual(project_table["gui-scripts"]["deskcheck"], "deskcheck.app:main")

    def test_generated_file_list_avoids_private_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            files = list_generated_files(project)
            self.assertNotIn(".venv", files)
            self.assertNotIn("private-notes.txt", files)
            self.assertIn("src/deskcheck/resources/default_checklist.txt", files)

    def test_missing_resource_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            (project.root / "src" / "deskcheck" / "resources" / "default_checklist.txt").unlink()
            errors = validate_generated_project(project)
            self.assertIn("Missing src/deskcheck/resources/default_checklist.txt.", errors)

    def test_requires_python_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            pyproject = project.root / "pyproject.toml"
            pyproject.write_text(
                pyproject.read_text(encoding="utf-8").replace(">=3.14", ">=3.12"),
                encoding="utf-8",
            )
            errors = validate_generated_project(project)
            self.assertIn("Project must declare Python 3.14 support.", errors)

    def test_generated_app_supports_module_execution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = create_project(Path(temporary) / "deskcheck")
            app_source = (project.root / "src" / "deskcheck" / "app.py").read_text(
                encoding="utf-8"
            )
            self.assertIn('if __name__ == "__main__":', app_source)
            self.assertIn("raise SystemExit(main())", app_source)


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PackageReadyChecklistTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a package-ready desktop checklist project")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
    else:
        run_demo()


if __name__ == "__main__":
    main()
```

Run the default project generator:

```powershell
uv run --python 3.14 python package_ready_checklist.py
```

Run the capstone tests:

```powershell
uv run --python 3.14 python package_ready_checklist.py --test
```

After the project is generated, a real next step would be to create a virtual environment, install a build backend, and run a package build from the generated project root. For course safety, this capstone does not upload packages or install unverified dependencies automatically.

## ⚠️ Common Mistakes

- Calling a generated skeleton "released" before building and installing it in a fresh environment.
- Putting the GUI script target in metadata but forgetting to keep `main()` import-safe.
- Bundling user data as if it were a package resource.
- Running package builds from the wrong directory.
- Uploading practice packages to public indexes without checking names, metadata, license, and ownership.

## 💡 Reminder

The capstone proves package readiness. Actual distribution still needs a fresh-environment install test and, for end users, a platform-specific distribution decision.

## 🧼 Clean-Code Lens

- Keep project generation deterministic.
- Keep the installed app's startup in `deskcheck.app:main`.
- Keep resources under the package and user data outside the package.
- Keep smoke checks headless.
- Keep public metadata fictional and safe for practice.

## 🧪 Practice Tasks

1. Add a command-line script entry point named `deskcheck-check` that runs only smoke checks.
2. Add a `LICENSE` file to the generated project and validate that it exists.
3. Extend the resource checklist with one accessibility review item.
4. Add a generated `CHANGELOG.md` and include the current version.
5. Write the manual test steps for launching the GUI with `--show` after installation.

## ✅ Knowledge Check

1. Why does this capstone generate a `src/` project instead of one loose script?
2. What does `[project.gui-scripts]` provide?
3. Why does the capstone avoid uploading or installing dependencies automatically?
4. Which files are bundled resources in this project?
5. What test would you run before asking another person to try the GUI?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: [project.scripts]
  TARGET: deskcheck.app:run_checks wrapper or command function
  TEST: metadata contains entry
END

TASK 2
BEGIN
  WRITE: LICENSE
  VALIDATE: file exists
  REPORT: missing license
END

TASK 3
BEGIN
  EDIT: DEFAULT_RESOURCE
  INCLUDE: keyboard or focus review
END

TASK 4
BEGIN
  WRITE: CHANGELOG.md
  INCLUDE: 0.1.0 and packaging smoke checks
END

TASK 5
BEGIN
  INSTALL: fresh environment
  RUN: headless check
  LAUNCH: GUI intentionally
  CHECK: close, keyboard, status text, resource loading
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: importable package, Windows GUI launcher, supply-chain safety, default_checklist resource, fresh-environment smoke check
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Official Python 3.14 documentation: importlib.resources](https://docs.python.org/3.14/library/importlib.resources.html)
- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Installable desktop apps need metadata, entry points, resources, and tests.
- GUI launch should be explicit and import-safe.
- Package readiness is not the same as final distribution.
- Fresh-environment smoke checks are the next professional gate.
