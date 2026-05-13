# Build-Ready Package Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine Month 03 concepts into a build-readiness review workflow.
- Validate `pyproject.toml` fields, source layout, README, and license references.
- Keep the capstone local-only and safe before real build or publish commands.
- Explain what should be fixed before a package creates release artifacts.

## 🧠 Layman Explanation

Before a package is built, a professional team does a desk check. They make sure the instruction card is readable, the source files are in the right place, and the package does not carry private or misleading information.

> Key mental model: a build-ready package is not necessarily publish-ready, but it has enough honest structure for the next packaging step.

This capstone creates a small local reviewer for a fictional package. It does not install dependencies, upload files, or contact package indexes.

## 🌍 Why This Matters

Packaging mistakes become expensive later. A bad name, missing README, wrong Python support range, or hidden private URL may not show up until CI, release review, or user installation. A small local review tool gives learners a repeatable habit before they learn wheels, source distributions, and publishing workflows.

## 📚 Concept Walkthrough

| Review Area | Pass Signal | Fix Before Building |
|---|---|---|
| `pyproject.toml` parse | TOML loads successfully | Syntax error or unreadable file. |
| Build system | Backend and requirements present | Missing backend, empty requirements. |
| Project metadata | Name, version, description, README, Python support | Missing identity or unsupported version claim. |
| Source layout | `src/<import_package>/__init__.py` exists | Package code not discoverable. |
| Public safety | No tokens, private paths, or private indexes | Sensitive value in metadata. |

## 💻 Code Example

The script below builds a fictional local scaffold under `generated/`, reviews it, and runs deterministic tests. It is intentionally local-only.

```python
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
```

## ⚠️ Common Mistakes

- Calling a project build-ready because it works from the repository root.
- Checking metadata but forgetting the actual source package marker.
- Treating a passing local review as permission to publish.
- Leaving generated capstone files inside source packages.
- Writing tests that assert exact machine-specific paths or network behavior.

## 💡 Reminder

Build-ready means the local package shape is coherent. Publish-ready comes later and adds artifact, index, credential, and release checks.

## 🧼 Clean-Code Lens

- Keep validation functions separate from CLI argument parsing.
- Return structured review results instead of only printing text.
- Use deterministic tests that do not depend on the user's machine.
- Keep generated files in a contained `generated/` path.

## 🧪 Practice Tasks

1. Add a check that warns if `requires-python` is missing `3.14`.
2. Add a check that confirms `[tool.setuptools.packages.find]` uses `where = ["src"]`.
3. Extend the test suite with a missing `LICENSE` case.
4. Write a review note explaining why this tool does not run `pip`, `build`, or upload commands.

## ✅ Knowledge Check

1. What is the difference between build-ready and publish-ready?
2. Why does the capstone inspect the source tree as well as `pyproject.toml`?
3. Why should the review avoid importing project code?
4. What makes the test suite deterministic?
5. Why is a contained `generated/` path safer than writing into user folders?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  READ: project.requires-python
  CHECK: contains supported baseline
  REPORT: warning if absent
END

TASK 2
BEGIN
  READ: tool setuptools packages find
  EXPECT: where list equals src
END

TASK 3
BEGIN
  ARRANGE: sample project
  MUTATE: remove LICENSE
  ASSERT: license issue appears
END

TASK 4
BEGIN
  EXPLAIN: local-only review, no credentials, no network, no install side effects
  DISTINGUISH: review before build
END
```

## 🔗 Resources

- [Python Packaging User Guide: Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A build-ready package has coherent metadata, backend configuration, source layout, and public-safe fields.
- Local review tools should be deterministic and side-effect-limited.
- Metadata review comes before artifact building and publishing.
- The safest beginner packaging workflow is inspect, validate, test, then build in later lessons.

