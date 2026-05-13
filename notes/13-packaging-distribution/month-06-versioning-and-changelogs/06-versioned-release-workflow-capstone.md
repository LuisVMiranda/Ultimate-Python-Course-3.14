# Versioned Release Workflow Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create controlled local release files for a fictional package.
- Validate version alignment across metadata, package code, changelog, and artifact names.
- Reject release notes that expose private markers.
- Write a deterministic release-readiness report.

## 🧠 Layman Explanation

This capstone is a release desk check. Before a package gets built, uploaded, announced, or installed by users, you pause and ask: do all labels agree, does the changelog explain the release, and did we avoid leaking private information?

> Key mental model: a versioned release should be boring because every piece of evidence agrees.

The script creates practice files under `generated/` so you can run the workflow without touching real package projects or publishing credentials.

## 🌍 Why This Matters

Professional release work is mostly disciplined verification. A versioned-release report helps reviewers catch mismatched metadata, stale artifact names, vague changelog entries, and accidental private markers before those mistakes become public.

This capstone uses Packaging and Distribution habits from previous months: local files, clear metadata, controlled generated output, no package-index calls, no shell execution, and no publishing.

## 📚 Concept Walkthrough

| Capstone Piece | Purpose | Professional Habit |
|---|---|---|
| Planned version | Defines the release target | Review against one explicit label |
| `pyproject.toml` | Stores package metadata | Keep build inputs traceable |
| `__init__.py` | Shows runtime package version | Help support reports match metadata |
| `CHANGELOG.md` | Explains user impact | Release notes must be useful |
| Artifact names | Represent built outputs | Catch stale or mismatched files |
| Report JSON | Captures evidence | Make release decisions reviewable |

## 💻 Code Example

Run this script from the repository root or a practice folder. It writes generated demo files under `generated/month06-versioned-release/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re
import tomllib
import unittest


VERSION_PATTERN = re.compile(r"^[0-9]+(?:\.[0-9]+)*(?:(?:a|b|rc)[0-9]+)?(?:\.post[0-9]+)?(?:\.dev[0-9]+)?$")
INIT_VERSION_PATTERN = re.compile(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]", re.MULTILINE)
CHANGELOG_HEADING_PATTERN = re.compile(r"^## \[(?P<version>[^\]]+)\] - (?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})$", re.MULTILINE)
FORBIDDEN_MARKERS = ("token", "secret", ".env", "private-index", "customer:")


@dataclass(frozen=True)
class ReleaseInputs:
    root: Path
    distribution_name: str
    import_name: str
    planned_version: str


@dataclass(frozen=True)
class ReleaseReport:
    planned_version: str
    metadata_version: str | None
    package_version: str | None
    changelog_versions: tuple[str, ...]
    artifact_versions: tuple[str, ...]
    issues: tuple[str, ...]


def create_demo_release(inputs: ReleaseInputs) -> None:
    package_dir = inputs.root / "src" / inputs.import_name
    dist_dir = inputs.root / "dist"
    package_dir.mkdir(parents=True, exist_ok=True)
    dist_dir.mkdir(parents=True, exist_ok=True)

    (inputs.root / "pyproject.toml").write_text(
        "[project]\n"
        f"name = '{inputs.distribution_name}'\n"
        f"version = '{inputs.planned_version}'\n",
        encoding="utf-8",
    )
    (package_dir / "__init__.py").write_text(
        f"__version__ = '{inputs.planned_version}'\n",
        encoding="utf-8",
    )
    (inputs.root / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        f"## [{inputs.planned_version}] - 2026-05-09\n"
        "- Added release validation that catches version drift before publishing.\n",
        encoding="utf-8",
    )
    artifact_prefix = inputs.distribution_name.replace("-", "_")
    (dist_dir / f"{artifact_prefix}-{inputs.planned_version}-py3-none-any.whl").write_text("", encoding="utf-8")
    (dist_dir / f"{artifact_prefix}-{inputs.planned_version}.tar.gz").write_text("", encoding="utf-8")


def read_metadata_version(path: Path) -> str | None:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    version = data.get("project", {}).get("version")
    return version if isinstance(version, str) else None


def read_package_version(path: Path) -> str | None:
    match = INIT_VERSION_PATTERN.search(path.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def read_changelog_versions(path: Path) -> tuple[str, ...]:
    text = path.read_text(encoding="utf-8")
    return tuple(match.group("version") for match in CHANGELOG_HEADING_PATTERN.finditer(text))


def read_artifact_versions(dist_dir: Path, distribution_name: str) -> tuple[str, ...]:
    versions: list[str] = []
    prefix = distribution_name.replace("-", "_") + "-"

    for path in sorted(dist_dir.iterdir()):
        name = path.name
        if name.endswith(".whl"):
            parts = name.split("-")
            if len(parts) >= 2:
                versions.append(parts[1])
        elif name.startswith(prefix) and name.endswith(".tar.gz"):
            versions.append(name[len(prefix) : -len(".tar.gz")])

    return tuple(versions)


def contains_forbidden_marker(path: Path) -> bool:
    text = path.read_text(encoding="utf-8").lower()
    return any(marker in text for marker in FORBIDDEN_MARKERS)


def review_release(inputs: ReleaseInputs) -> ReleaseReport:
    metadata_version = read_metadata_version(inputs.root / "pyproject.toml")
    package_version = read_package_version(inputs.root / "src" / inputs.import_name / "__init__.py")
    changelog_versions = read_changelog_versions(inputs.root / "CHANGELOG.md")
    artifact_versions = read_artifact_versions(inputs.root / "dist", inputs.distribution_name)
    issues: list[str] = []

    if not VERSION_PATTERN.fullmatch(inputs.planned_version):
        issues.append("Planned version does not use the beginner-supported version shape")

    for label, version in (("metadata", metadata_version), ("package", package_version)):
        if version != inputs.planned_version:
            issues.append(f"{label} version does not match planned version")

    if inputs.planned_version not in changelog_versions:
        issues.append("Changelog is missing the planned version")

    if len(artifact_versions) != 2:
        issues.append("Expected exactly two artifact version signals")

    if any(version != inputs.planned_version for version in artifact_versions):
        issues.append("Artifact version does not match planned version")

    for path in (inputs.root / "CHANGELOG.md", inputs.root / "pyproject.toml"):
        if contains_forbidden_marker(path):
            issues.append(f"Forbidden private marker found in {path.name}")

    return ReleaseReport(
        planned_version=inputs.planned_version,
        metadata_version=metadata_version,
        package_version=package_version,
        changelog_versions=changelog_versions,
        artifact_versions=artifact_versions,
        issues=tuple(issues),
    )


def write_report(report: ReleaseReport, output_path: Path) -> None:
    output_path.write_text(
        json.dumps(
            {
                "planned_version": report.planned_version,
                "metadata_version": report.metadata_version,
                "package_version": report.package_version,
                "changelog_versions": list(report.changelog_versions),
                "artifact_versions": list(report.artifact_versions),
                "issues": list(report.issues),
                "ready_for_next_gate": not report.issues,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


class ReleaseWorkflowTests(unittest.TestCase):
    def test_version_pattern_accepts_common_final_release(self) -> None:
        self.assertRegex("0.6.0", VERSION_PATTERN)

    def test_version_pattern_rejects_v_prefix(self) -> None:
        self.assertNotRegex("v0.6.0", VERSION_PATTERN)

    def test_report_flags_artifact_mismatch(self) -> None:
        root = Path("generated/month06-versioned-release-test")
        inputs = ReleaseInputs(root, "ledger-tools", "ledger_tools", "0.6.0")
        create_demo_release(inputs)
        stale = root / "dist" / "ledger_tools-0.5.0-py3-none-any.whl"
        stale.write_text("", encoding="utf-8")
        report = review_release(inputs)
        self.assertIn("Expected exactly two artifact version signals", report.issues)
        self.assertIn("Artifact version does not match planned version", report.issues)

    def test_forbidden_marker_detection(self) -> None:
        path = Path("generated/month06-marker-test/CHANGELOG.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Removed private-index setting from docs.", encoding="utf-8")
        self.assertTrue(contains_forbidden_marker(path))


def main() -> int:
    parser = argparse.ArgumentParser(description="Review a local versioned release workflow.")
    parser.add_argument("--output", default="generated/month06-versioned-release")
    parser.add_argument("--version", default="0.6.0")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ReleaseWorkflowTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    inputs = ReleaseInputs(Path(args.output), "ledger-tools", "ledger_tools", args.version)
    create_demo_release(inputs)
    report = review_release(inputs)
    report_path = inputs.root / "release-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if not report.issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The capstone reports readiness for the next gate, not readiness for upload. A later publishing workflow still needs a clean build, clean install test, approval, credentials handled outside source files, and a dry-run checklist.

## ⚠️ Common Mistakes

- Treating a local report as permission to publish immediately.
- Forgetting to check both metadata and runtime-visible version.
- Leaving stale artifacts in `dist/`.
- Writing changelog entries that do not mention the planned version.
- Including private markers, credentials, customer names, or internal-only URLs in release files.

## 💡 Reminder

Publishing should be the last step after local evidence agrees, not the tool you use to discover version mistakes.

## 🧼 Clean-Code Lens

- Keep release inputs explicit.
- Separate demo-file creation, reading, review, and reporting.
- Write deterministic tests for validation rules.
- Keep generated files in a known workspace folder.
- Avoid shell execution, package-index calls, publishing credentials, and private local paths.

## 🧪 Practice Tasks

1. Change the capstone version to `0.7.0rc1` and review the generated report.
2. Add a stale sdist artifact and predict the report issues.
3. Add a changelog privacy check for `customer-name`.
4. Write a short release gate checklist that comes after this report.

## ✅ Knowledge Check

1. What evidence does the capstone compare?
2. Why does the capstone stop before publishing?
3. Why should stale artifacts block release readiness?
4. Why does the script reject private markers in release files?
5. What should the next gate verify after this local report?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: planned version, pyproject, package code, changelog, artifacts
END

QUESTION 2
BEGIN
  CONSIDER: credentials, approval, package index permanence, separate workflow
END

QUESTION 3
BEGIN
  CONSIDER: accidental upload, wrong version, user confusion
END

QUESTION 4
BEGIN
  CONSIDER: privacy, secrets, internal context, public release files
END

QUESTION 5
BEGIN
  CONSIDER: clean build, clean install, artifact inspection, dry-run publish
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Version specifiers](https://packaging.python.org/specifications/version-specifiers/)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)

## 🧭 Takeaways

- A versioned release workflow checks multiple evidence sources before publishing.
- Local reports make release decisions easier to review.
- Publishing credentials and package-index actions belong outside beginner release-validation scripts.

