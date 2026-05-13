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