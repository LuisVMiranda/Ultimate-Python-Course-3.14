from __future__ import annotations

import argparse
import re
import sys
import tomllib
import unittest
from dataclasses import dataclass
from pathlib import Path


sys.dont_write_bytecode = True

SAMPLE_PYPROJECT = """
[build-system]
requires = ["setuptools >= 77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "support-ticket-summary"
version = "0.1.0"
description = "Summarize fictional support tickets for training."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [{ name = "Learning Team" }]
dependencies = []
classifiers = [
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.14",
]

[tool.setuptools.packages.find]
where = ["src"]
"""

PRIVATE_MARKERS = ("token=", "password=", "c:\\\\users\\\\", "/home/", "private-index")
REQUIRED_PROJECT_FIELDS = ("name", "version", "description", "readme", "requires-python")


@dataclass(frozen=True)
class ReviewResult:
    project_name: str
    import_name: str
    issues: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.issues


def distribution_to_import_name(name: str) -> str:
    normalized = re.sub(r"[-.]+", "_", name.strip().lower())
    normalized = re.sub(r"[^a-z0-9_]", "", normalized)
    return normalized


def read_pyproject(project_root: Path) -> dict[str, object]:
    path = project_root / "pyproject.toml"
    with path.open("rb") as file:
        return tomllib.load(file)


def review_project(project_root: Path) -> ReviewResult:
    issues: list[str] = []

    try:
        data = read_pyproject(project_root)
    except FileNotFoundError:
        return ReviewResult("<missing>", "<missing>", ("Missing pyproject.toml.",))
    except tomllib.TOMLDecodeError as error:
        return ReviewResult("<invalid>", "<invalid>", (f"Invalid TOML near line {error.lineno}.",))

    build_system = data.get("build-system")
    project = data.get("project")
    if not isinstance(build_system, dict):
        issues.append("Missing [build-system] table.")
        build_system = {}
    if not isinstance(project, dict):
        issues.append("Missing [project] table.")
        project = {}

    requires = build_system.get("requires")
    backend = build_system.get("build-backend")
    if not isinstance(requires, list) or not requires:
        issues.append("build-system.requires must be a non-empty list.")
    if not isinstance(backend, str) or not backend.strip():
        issues.append("build-system.build-backend must be a non-empty string.")

    for field in REQUIRED_PROJECT_FIELDS:
        if not str(project.get(field, "")).strip():
            issues.append(f"Missing project.{field}.")

    project_name = str(project.get("name", ""))
    import_name = distribution_to_import_name(project_name)
    expected_init = project_root / "src" / import_name / "__init__.py"
    if project_name and not expected_init.exists():
        issues.append(f"Missing import package marker: {expected_init.as_posix()}.")

    readme = project.get("readme")
    if isinstance(readme, str) and not (project_root / readme).exists():
        issues.append(f"README file does not exist: {readme}.")

    license_value = str(project.get("license", ""))
    if license_value and not (project_root / "LICENSE").exists():
        issues.append("License metadata exists but LICENSE file is missing.")

    metadata_values = [str(project.get("readme", "")), *[str(item) for item in project.get("dependencies", [])]]
    lowered_values = " ".join(metadata_values).lower()
    if any(marker in lowered_values for marker in PRIVATE_MARKERS):
        issues.append("Metadata contains private path, token, or private index marker.")

    return ReviewResult(project_name or "<missing>", import_name or "<missing>", tuple(issues))


def create_sample_project(root: Path) -> Path:
    project_root = root / "support-ticket-summary"
    package_root = project_root / "src" / "support_ticket_summary"
    package_root.mkdir(parents=True, exist_ok=True)
    (project_root / "pyproject.toml").write_text(SAMPLE_PYPROJECT.strip() + "\n", encoding="utf-8")
    (project_root / "README.md").write_text("# Support Ticket Summary\n", encoding="utf-8")
    (project_root / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (package_root / "__init__.py").write_text('__version__ = "0.1.0"\n', encoding="utf-8")
    return project_root


class ReviewTests(unittest.TestCase):
    def test_review_passes_for_sample_project(self) -> None:
        root = Path("generated/month03-pyproject-capstone-tests")
        project_root = create_sample_project(root)
        result = review_project(project_root)
        self.assertTrue(result.passed, result.issues)
        self.assertEqual(result.import_name, "support_ticket_summary")

    def test_missing_readme_is_reported(self) -> None:
        root = Path("generated/month03-pyproject-missing-readme")
        project_root = create_sample_project(root)
        (project_root / "README.md").unlink()
        result = review_project(project_root)
        self.assertIn("README file does not exist: README.md.", result.issues)

    def test_private_dependency_marker_is_reported(self) -> None:
        root = Path("generated/month03-pyproject-private-marker")
        project_root = create_sample_project(root)
        text = (project_root / "pyproject.toml").read_text(encoding="utf-8")
        text = text.replace("dependencies = []", 'dependencies = ["private-index.example/internal-tool"]')
        (project_root / "pyproject.toml").write_text(text, encoding="utf-8")
        result = review_project(project_root)
        self.assertIn("Metadata contains private path, token, or private index marker.", result.issues)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Review a local package scaffold.")
    parser.add_argument("--root", default="generated/month03-pyproject-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ReviewTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    project_root = create_sample_project(Path(args.root))
    review = review_project(project_root)
    print(f"project: {review.project_name}")
    print(f"import package: {review.import_name}")
    print("status: ready for build review" if review.passed else "status: needs fixes")
    for issue in review.issues:
        print(f"- {issue}")
    return 0 if review.passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
