# Dependency Review Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create controlled package metadata for dependency review practice.
- Check runtime dependencies, optional extras, dependency groups, lock evidence, and private markers.
- Write a deterministic dependency hygiene report.
- Explain which release gates still remain after the report passes.

## 🧠 Layman Explanation

This capstone is a dependency review desk. Before a package release, you gather the dependency evidence in one place: what users need, what optional features need, what maintainers need, what repeatability evidence exists, and whether anything private leaked into the files.

> Key mental model: a dependency report should make release risk visible before users discover it for you.

The script writes fictional files under `generated/`. It does not install packages, query indexes, build artifacts, publish anything, or validate live vulnerability status.

## 🌍 Why This Matters

Dependency review is a professional release habit. It connects packaging metadata, security awareness, testing discipline, and documentation. A clear report helps reviewers decide whether the project is ready for deeper gates such as clean installs, test suites, vulnerability scanning, artifact inspection, and dry-run publishing.

This capstone applies Packaging and Distribution review, Cybersecurity review, Testing and Quality review, and Proofreading review together.

## 📚 Concept Walkthrough

| Report Area | Evidence Checked | Release Value |
|---|---|---|
| Python support | `requires-python` | Communicates supported interpreter range |
| Runtime dependencies | `[project].dependencies` | Shows what every user receives |
| Optional extras | `[project.optional-dependencies]` | Keeps feature dependencies user-selectable |
| Dependency groups | `[dependency-groups]` | Keeps maintainer tools out of runtime metadata |
| Lock evidence | Local review JSON | Records repeatability evidence without overclaiming |
| Private markers | File text scan | Blocks secrets, private indexes, and local paths |

## 💻 Code Example

Run this script from the repository root or a practice folder. It writes controlled demo files and a report under `generated/month08-dependency-review/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re
import tomllib
import unittest


PROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.8.0"
requires-python = ">=3.14"
dependencies = [
  "python-dateutil>=2.9",
  "rich>=13",
]

[project.optional-dependencies]
charts = ["matplotlib>=3.9"]
postgres = ["psycopg[binary]>=3.2"]

[dependency-groups]
test = ["pytest>=8", "coverage[toml]>=7"]
lint = ["ruff>=0.6"]
quality = [{include-group = "test"}, {include-group = "lint"}]
"""

LOCK_REVIEW = {
    "environment": "python-3.14-training",
    "lock_file_reviewed": True,
    "tests_passed": True,
    "claim": "Lock evidence supports repeatability but does not prove security.",
}

DEPENDENCY_PURPOSES = {
    "python-dateutil": "Parse fictional ledger dates from partner CSV exports.",
    "rich": "Render optional terminal tables for local operator reports.",
    "matplotlib": "Render local chart files for the charts extra.",
    "psycopg": "Support the postgres extra in controlled training databases.",
}

FORBIDDEN_MARKERS = ("token", "password", ".env", "private-index", "C:\\Users\\", "customer:")


@dataclass(frozen=True)
class DependencyReport:
    missing_python_requirement: bool
    runtime_dependencies_without_bounds: tuple[str, ...]
    runtime_dependencies_without_purpose: tuple[str, ...]
    empty_extras: tuple[str, ...]
    missing_extra_purposes: tuple[str, ...]
    duplicate_group_names: tuple[str, ...]
    invalid_group_items: tuple[str, ...]
    missing_lock_evidence: bool
    overclaimed_lock_evidence: bool
    forbidden_markers: tuple[str, ...]

    @property
    def ready_for_release_review(self) -> bool:
        return not (
            self.missing_python_requirement
            or self.runtime_dependencies_without_bounds
            or self.runtime_dependencies_without_purpose
            or self.empty_extras
            or self.missing_extra_purposes
            or self.duplicate_group_names
            or self.invalid_group_items
            or self.missing_lock_evidence
            or self.overclaimed_lock_evidence
            or self.forbidden_markers
        )


def create_demo_files(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(PROJECT_TEXT.strip() + "\n", encoding="utf-8")
    (root / "lock-review.json").write_text(json.dumps(LOCK_REVIEW, indent=2), encoding="utf-8")


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def distribution_name(requirement_text: str) -> str:
    cleaned = requirement_text.split(";", 1)[0].strip()
    match = re.match(r"([A-Za-z0-9][A-Za-z0-9._-]*)", cleaned)
    return normalize_name(match.group(1)) if match else ""


def has_visible_bound(requirement_text: str) -> bool:
    return any(operator in requirement_text for operator in (">=", "~=", ">", "<", "!=", "=="))


def load_pyproject(root: Path) -> dict:
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def review_group_names(groups: dict[str, object]) -> tuple[str, ...]:
    findings: list[str] = []
    seen: dict[str, str] = {}
    for original_name in groups:
        normalized = normalize_name(original_name)
        previous = seen.get(normalized)
        if previous is not None:
            findings.append(f"{original_name} duplicates {previous}")
        seen[normalized] = original_name
    return tuple(findings)


def review_group_items(groups: dict[str, object]) -> tuple[str, ...]:
    findings: list[str] = []
    normalized_names = {normalize_name(name) for name in groups}
    for group_name, raw_items in groups.items():
        if not isinstance(raw_items, list):
            findings.append(f"{group_name}: group is not a list")
            continue
        for item in raw_items:
            if isinstance(item, str):
                continue
            if isinstance(item, dict) and set(item) == {"include-group"}:
                included = normalize_name(str(item["include-group"]))
                if included not in normalized_names:
                    findings.append(f"{group_name}: missing include {item['include-group']}")
                continue
            findings.append(f"{group_name}: invalid item {item!r}")
    return tuple(findings)


def scan_forbidden_markers(root: Path) -> tuple[str, ...]:
    combined = ""
    for path in (root / "pyproject.toml", root / "lock-review.json"):
        if path.exists():
            combined += path.read_text(encoding="utf-8").lower()
    return tuple(marker for marker in FORBIDDEN_MARKERS if marker.lower() in combined)


def build_dependency_report(root: Path) -> DependencyReport:
    data = load_pyproject(root)
    project = data.get("project", {})
    dependencies = project.get("dependencies", []) if isinstance(project, dict) else []
    optional = project.get("optional-dependencies", {}) if isinstance(project, dict) else {}
    groups = data.get("dependency-groups", {})
    lock_path = root / "lock-review.json"
    lock_text = lock_path.read_text(encoding="utf-8").lower() if lock_path.exists() else ""

    runtime_without_bounds: list[str] = []
    runtime_without_purpose: list[str] = []
    if isinstance(dependencies, list):
        for item in dependencies:
            if not isinstance(item, str):
                continue
            name = distribution_name(item)
            if not has_visible_bound(item):
                runtime_without_bounds.append(item)
            if name not in DEPENDENCY_PURPOSES:
                runtime_without_purpose.append(item)

    empty_extras: list[str] = []
    missing_extra_purposes: list[str] = []
    if isinstance(optional, dict):
        for extra_name, extra_dependencies in optional.items():
            if not isinstance(extra_dependencies, list) or not extra_dependencies:
                empty_extras.append(str(extra_name))
                continue
            for item in extra_dependencies:
                if isinstance(item, str) and distribution_name(item) not in DEPENDENCY_PURPOSES:
                    missing_extra_purposes.append(f"{extra_name}: {item}")

    group_map = groups if isinstance(groups, dict) else {}

    return DependencyReport(
        missing_python_requirement=not isinstance(project.get("requires-python"), str),
        runtime_dependencies_without_bounds=tuple(runtime_without_bounds),
        runtime_dependencies_without_purpose=tuple(runtime_without_purpose),
        empty_extras=tuple(empty_extras),
        missing_extra_purposes=tuple(missing_extra_purposes),
        duplicate_group_names=review_group_names(group_map),
        invalid_group_items=review_group_items(group_map),
        missing_lock_evidence=not lock_path.exists(),
        overclaimed_lock_evidence="proves security" in lock_text,
        forbidden_markers=scan_forbidden_markers(root),
    )


def write_report(report: DependencyReport, path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "missing_python_requirement": report.missing_python_requirement,
                "runtime_dependencies_without_bounds": list(report.runtime_dependencies_without_bounds),
                "runtime_dependencies_without_purpose": list(report.runtime_dependencies_without_purpose),
                "empty_extras": list(report.empty_extras),
                "missing_extra_purposes": list(report.missing_extra_purposes),
                "duplicate_group_names": list(report.duplicate_group_names),
                "invalid_group_items": list(report.invalid_group_items),
                "missing_lock_evidence": report.missing_lock_evidence,
                "overclaimed_lock_evidence": report.overclaimed_lock_evidence,
                "forbidden_markers": list(report.forbidden_markers),
                "ready_for_release_review": report.ready_for_release_review,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


class DependencyReviewTests(unittest.TestCase):
    def test_distribution_name_normalizes_common_spellings(self) -> None:
        self.assertEqual("python-dateutil", distribution_name("python_dateutil>=2.9"))

    def test_missing_bound_blocks_release_review(self) -> None:
        root = Path("generated/month08-missing-bound-test")
        create_demo_files(root)
        pyproject = root / "pyproject.toml"
        pyproject.write_text(pyproject.read_text(encoding="utf-8").replace('"rich>=13",', '"rich",'), encoding="utf-8")
        report = build_dependency_report(root)
        self.assertIn("rich", report.runtime_dependencies_without_bounds)
        self.assertFalse(report.ready_for_release_review)

    def test_private_marker_blocks_release_review(self) -> None:
        root = Path("generated/month08-private-marker-test")
        create_demo_files(root)
        pyproject = root / "pyproject.toml"
        pyproject.write_text(pyproject.read_text(encoding="utf-8") + "# private-index\n", encoding="utf-8")
        report = build_dependency_report(root)
        self.assertIn("private-index", report.forbidden_markers)
        self.assertFalse(report.ready_for_release_review)

    def test_cleaned_metadata_can_pass_report(self) -> None:
        root = Path("generated/month08-clean-report-test")
        create_demo_files(root)
        report = build_dependency_report(root)
        self.assertTrue(report.ready_for_release_review)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local dependency hygiene report.")
    parser.add_argument("--output", default="generated/month08-dependency-review")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(DependencyReviewTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    create_demo_files(root)
    report = build_dependency_report(root)
    report_path = root / "dependency-review-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.ready_for_release_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The tests intentionally create an unbounded `rich` entry so learners can see how a finding blocks release review. The default demo writes a passing report so the command itself stays friendly for first-time practice.

## ⚠️ Common Mistakes

- Treating this report as a live vulnerability scan.
- Assuming a local lock review proves all platforms and Python versions work.
- Forgetting to write purpose notes for dependencies in extras.
- Mixing maintainer tools into runtime dependencies.
- Leaving private index names, tokens, local paths, or customer markers in public release files.

## 💡 Reminder

A dependency report prepares a package for deeper release gates. It does not replace installation tests, security review, artifact inspection, or publishing approval.

## 🧼 Clean-Code Lens

- Keep file creation, parsing, metadata review, marker scanning, and JSON output separate.
- Parse TOML with `tomllib` and structured dictionaries.
- Keep dependency-name extraction simple and honest; use packaging-aware tools for full grammar validation.
- Return typed report data before formatting output.
- Keep tests deterministic and local-only.

## 🧪 Practice Tasks

1. Add a purpose note for a new `csvkit` optional dependency.
2. Add an empty `docs` extra and predict the report field.
3. Add a duplicate dependency group name such as `quality-checks` and `quality_checks`.
4. Change the lock claim to say "proves security" and explain why that should fail.
5. Write a release checklist that comes after this report passes.

## ✅ Knowledge Check

1. Which files does the capstone create?
2. Why does `rich` block release review in the first generated report?
3. Why are private markers scanned across both metadata and lock evidence?
4. Why is `distribution_name()` not a full dependency parser?
5. What gates remain after this dependency report passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: pyproject.toml, lock-review.json, dependency-review-report.json
END

QUESTION 2
BEGIN
  CONSIDER: runtime dependency, missing visible version bound
END

QUESTION 3
BEGIN
  CONSIDER: public release evidence, private index, credentials, local paths
END

QUESTION 4
BEGIN
  CONSIDER: PEP 508 grammar, markers, URLs, extras, specialized tooling
END

QUESTION 5
BEGIN
  CONSIDER: clean install, tests, vulnerability scan, build, artifact inspection, approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Dependency Groups](https://packaging.python.org/en/latest/specifications/dependency-groups/)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)

## 🧭 Takeaways

- Dependency hygiene combines metadata, purpose notes, optional feature boundaries, maintainer-tool boundaries, repeatability evidence, and privacy checks.
- A deterministic local report is useful release evidence.
- Passing the report means "ready for deeper release checks," not "ready to publish immediately."
