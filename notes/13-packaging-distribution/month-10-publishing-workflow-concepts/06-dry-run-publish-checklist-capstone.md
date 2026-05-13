# Dry-Run Publish Checklist Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create controlled dry-run publish evidence for a fictional package.
- Check metadata, artifacts, version history, index target, policy, approvals, and private-marker risk.
- Write a deterministic JSON report under `generated/`.
- Test the report logic without uploading packages or using credentials.

## 🧠 Layman Explanation

This capstone is a release meeting in code. The script creates a fictional package release folder, reads the evidence, and decides whether the release is ready for a release-owner decision. It does not publish. It only answers, "Would a responsible maintainer even continue toward publishing?"

> Key mental model: dry-run publishing should produce a clear stop-or-continue decision before any public action exists.

The script writes fictional files under `generated/`. It does not install packages, build artifacts, query package indexes, upload files, run shell commands, read secrets, use private package indexes, or handle real credentials.

## 🌍 Why This Matters

Professional packaging work is traceable. If a release goes wrong, maintainers need to know what evidence existed before upload: which version, which artifacts, which tests, which index target, which approvals, and which security checks. A dry-run checklist gives learners a disciplined path before they ever touch real publishing tools.

This capstone applies Packaging and Distribution review, Cybersecurity review, Testing and Quality review, and Proofreading review together.

## 📚 Concept Walkthrough

| Report Area | Evidence Checked | Release Value |
|---|---|---|
| Metadata | Name, version, Python requirement | Identifies the release clearly |
| Artifacts | Wheel and source distribution filenames | Prevents incomplete release sets |
| Version history | Intended version is unused | Protects immutability |
| Index target | TestPyPI or PyPI is explicit | Prevents target confusion |
| Policy | Trusted publishing and workflow boundaries | Reduces credential and workflow risk |
| Approval | Owner and reviewer count | Adds accountability |
| Privacy | Forbidden markers absent | Blocks secret or private-data leaks |

## 💻 Code Example

Run this script from the repository root or a practice folder. It writes controlled demo evidence and a report under `generated/month10-dry-run-publish-capstone/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re
import tomllib
import unittest


PYPROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "1.4.0"
requires-python = ">=3.14"
dependencies = []
"""

RELEASE_EVIDENCE = {
    "artifacts": [
        "ledger_tools-1.4.0-py3-none-any.whl",
        "ledger_tools-1.4.0.tar.gz",
    ],
    "previously_released_versions": ["1.2.0", "1.3.0"],
    "index_target": "testpypi",
    "tests_passed": True,
    "documentation_reviewed": True,
    "artifact_contents_reviewed": True,
    "release_owner": "packaging-maintainer",
    "reviewer_count": 2,
    "trusted_publisher_configured": True,
    "publish_workflow": "release.yml",
    "publish_workflow_is_narrow": True,
}

FORBIDDEN_MARKERS = (".env", "password", "private-index", "customer:", "secret=")
ARTIFACT_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9_.-]+)-(?P<version>[0-9][A-Za-z0-9_.!+]*)"
)


@dataclass(frozen=True)
class DryRunPublishReport:
    metadata_issues: tuple[str, ...]
    artifact_issues: tuple[str, ...]
    version_issues: tuple[str, ...]
    index_issues: tuple[str, ...]
    policy_issues: tuple[str, ...]
    approval_issues: tuple[str, ...]
    privacy_issues: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def blocking_issues(self) -> tuple[str, ...]:
        return (
            self.metadata_issues
            + self.artifact_issues
            + self.version_issues
            + self.index_issues
            + self.policy_issues
            + self.approval_issues
            + self.privacy_issues
        )

    @property
    def ready_for_release_owner_decision(self) -> bool:
        return not self.blocking_issues


def create_demo_files(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(PYPROJECT_TEXT.strip() + "\n", encoding="utf-8")
    (root / "release-evidence.json").write_text(
        json.dumps(RELEASE_EVIDENCE, indent=2),
        encoding="utf-8",
    )


def load_pyproject(root: Path) -> dict[str, object]:
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def load_evidence(root: Path) -> dict[str, object]:
    data = json.loads((root / "release-evidence.json").read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def artifact_kind(filename: str) -> str:
    if filename.endswith(".whl"):
        return "wheel"
    if filename.endswith(".tar.gz"):
        return "source-distribution"
    return "unknown"


def artifact_version(filename: str) -> str:
    if filename.endswith(".whl"):
        parts = filename.split("-")
        return parts[1] if len(parts) >= 2 else ""
    if filename.endswith(".tar.gz"):
        stem = filename.removesuffix(".tar.gz")
        parts = stem.rsplit("-", 1)
        return parts[1] if len(parts) == 2 else ""
    match = ARTIFACT_PATTERN.match(filename)
    return match.group("version") if match else ""


def strings_from(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    return tuple(item for item in value if isinstance(item, str))


def review_metadata(project: dict[str, object]) -> tuple[str, ...]:
    issues: list[str] = []
    if not isinstance(project.get("name"), str) or not str(project.get("name")).strip():
        issues.append("Project name is missing")
    if not isinstance(project.get("version"), str) or not str(project.get("version")).strip():
        issues.append("Project version is missing")
    if not isinstance(project.get("requires-python"), str):
        issues.append("Python requirement is missing")
    return tuple(issues)


def review_artifacts(project: dict[str, object], evidence: dict[str, object]) -> tuple[str, ...]:
    issues: list[str] = []
    artifacts = strings_from(evidence.get("artifacts"))
    kinds = {artifact_kind(filename) for filename in artifacts}
    versions = {artifact_version(filename) for filename in artifacts}
    project_version = str(project.get("version", ""))

    if "wheel" not in kinds:
        issues.append("Wheel artifact is missing")
    if "source-distribution" not in kinds:
        issues.append("Source distribution artifact is missing")
    if "unknown" in kinds:
        issues.append("Unknown artifact type is present")
    if versions != {project_version}:
        issues.append("Artifact versions do not match project version")
    if evidence.get("artifact_contents_reviewed") is not True:
        issues.append("Artifact contents were not reviewed")
    return tuple(issues)


def review_version(project: dict[str, object], evidence: dict[str, object]) -> tuple[str, ...]:
    version = str(project.get("version", ""))
    history = strings_from(evidence.get("previously_released_versions"))
    if version in history:
        return (f"Version {version} already appears in release history",)
    return ()


def review_index(evidence: dict[str, object]) -> tuple[str, ...]:
    target = str(evidence.get("index_target", ""))
    if target not in {"testpypi", "pypi"}:
        return ("Index target must be testpypi or pypi",)
    return ()


def review_policy(evidence: dict[str, object]) -> tuple[str, ...]:
    issues: list[str] = []
    if evidence.get("trusted_publisher_configured") is not True:
        issues.append("Trusted publisher is not documented")
    if evidence.get("publish_workflow") != "release.yml":
        issues.append("Publish workflow is not named release.yml")
    if evidence.get("publish_workflow_is_narrow") is not True:
        issues.append("Publish workflow is not narrow enough")
    return tuple(issues)


def review_approval(evidence: dict[str, object]) -> tuple[str, ...]:
    issues: list[str] = []
    if not str(evidence.get("release_owner", "")).strip():
        issues.append("Release owner is missing")
    if int(evidence.get("reviewer_count", 0)) < 2:
        issues.append("At least two reviewers are required")
    if evidence.get("tests_passed") is not True:
        issues.append("Local tests did not pass")
    if evidence.get("documentation_reviewed") is not True:
        issues.append("Documentation was not reviewed")
    return tuple(issues)


def review_privacy(root: Path) -> tuple[str, ...]:
    combined = ""
    for path in (root / "pyproject.toml", root / "release-evidence.json"):
        if path.exists():
            combined += path.read_text(encoding="utf-8").lower()
    return tuple(marker for marker in FORBIDDEN_MARKERS if marker.lower() in combined)


def build_dry_run_report(root: Path) -> DryRunPublishReport:
    data = load_pyproject(root)
    project = data.get("project", {})
    project_data = project if isinstance(project, dict) else {}
    evidence = load_evidence(root)
    warnings: list[str] = []

    if evidence.get("index_target") == "testpypi":
        warnings.append("TestPyPI rehearsal still requires separate production approval")

    return DryRunPublishReport(
        metadata_issues=review_metadata(project_data),
        artifact_issues=review_artifacts(project_data, evidence),
        version_issues=review_version(project_data, evidence),
        index_issues=review_index(evidence),
        policy_issues=review_policy(evidence),
        approval_issues=review_approval(evidence),
        privacy_issues=review_privacy(root),
        warnings=tuple(warnings),
    )


def write_report(report: DryRunPublishReport, path: Path) -> None:
    payload = {
        "metadata_issues": list(report.metadata_issues),
        "artifact_issues": list(report.artifact_issues),
        "version_issues": list(report.version_issues),
        "index_issues": list(report.index_issues),
        "policy_issues": list(report.policy_issues),
        "approval_issues": list(report.approval_issues),
        "privacy_issues": list(report.privacy_issues),
        "warnings": list(report.warnings),
        "blocking_issues": list(report.blocking_issues),
        "ready_for_release_owner_decision": report.ready_for_release_owner_decision,
        "live_publish_attempted": False,
        "credential_material_written": False,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


class DryRunPublishTests(unittest.TestCase):
    def test_clean_demo_is_ready_for_release_owner_decision(self) -> None:
        root = Path("generated/month10-clean-dry-run-test")
        create_demo_files(root)
        report = build_dry_run_report(root)
        self.assertTrue(report.ready_for_release_owner_decision)

    def test_reused_version_blocks_report(self) -> None:
        root = Path("generated/month10-reused-version-test")
        create_demo_files(root)
        evidence = load_evidence(root)
        evidence["previously_released_versions"] = ["1.4.0"]
        (root / "release-evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        report = build_dry_run_report(root)
        self.assertIn("Version 1.4.0 already appears in release history", report.version_issues)
        self.assertFalse(report.ready_for_release_owner_decision)

    def test_missing_artifact_review_blocks_report(self) -> None:
        root = Path("generated/month10-missing-artifact-review-test")
        create_demo_files(root)
        evidence = load_evidence(root)
        evidence["artifact_contents_reviewed"] = False
        (root / "release-evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        report = build_dry_run_report(root)
        self.assertIn("Artifact contents were not reviewed", report.artifact_issues)
        self.assertFalse(report.ready_for_release_owner_decision)

    def test_private_marker_blocks_report(self) -> None:
        root = Path("generated/month10-private-marker-test")
        create_demo_files(root)
        evidence = load_evidence(root)
        evidence["release_note"] = "Remove customer: example marker before release."
        (root / "release-evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        report = build_dry_run_report(root)
        self.assertIn("customer:", report.privacy_issues)
        self.assertFalse(report.ready_for_release_owner_decision)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local dry-run publish checklist report.")
    parser.add_argument("--output", default="generated/month10-dry-run-publish-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(DryRunPublishTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    create_demo_files(root)
    report = build_dry_run_report(root)
    report_path = root / "dry-run-publish-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.ready_for_release_owner_decision else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The clean demo is ready for a release-owner decision, not ready for automatic publishing. The warning about TestPyPI reminds you that rehearsal still needs separate production approval.

## ⚠️ Common Mistakes

- Calling a dry-run report "published."
- Forgetting to block a reused public version.
- Treating trusted publishing as proof that the package contents are safe.
- Allowing private markers in release notes or package evidence.
- Skipping human approval because local tests passed.

## 💡 Reminder

Dry-run publish readiness means "continue the review," not "upload now."

## 🧼 Clean-Code Lens

- Keep metadata, artifact, version, index, policy, approval, and privacy checks separate.
- Use `tomllib` for TOML parsing instead of ad hoc string parsing.
- Use `unittest` to prove both passing and blocking scenarios.
- Record whether live publishing or credential writing happened.
- Keep all generated evidence under predictable local folders.

## 🧪 Practice Tasks

1. Change the index target to `pypi` and decide which warning should disappear.
2. Remove the wheel artifact and predict the report.
3. Lower the reviewer count to `1` and explain the approval issue.
4. Change the workflow name and explain why the policy blocks the report.
5. Add a new check for release-note presence without adding upload behavior.

## ✅ Knowledge Check

1. What files does the capstone create?
2. Why does reused version history block release-owner readiness?
3. Why does the report include both warnings and blocking issues?
4. Why does the capstone test private-marker handling?
5. What gates remain after the capstone passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: pyproject.toml, release-evidence.json, dry-run-publish-report.json
END

QUESTION 2
BEGIN
  CONSIDER: immutability, public promise, fix forward
END

QUESTION 3
BEGIN
  CONSIDER: blocker, warning, reviewer decision
END

QUESTION 4
BEGIN
  CONSIDER: privacy, secrets, public package evidence
END

QUESTION 5
BEGIN
  CONSIDER: final approval, real permissions, upload, post-release checks
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Using TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/)
- [Python Packaging User Guide: Publishing package distribution releases using GitHub Actions CI/CD workflows](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)
- [PyPI Docs: Trusted Publishing security model and considerations](https://docs.pypi.org/trusted-publishers/security-model/)

## 🧭 Takeaways

- Dry-run publishing protects users by forcing evidence before upload.
- A useful report separates blockers, warnings, and later gates.
- Passing this capstone means the fictional package can continue to release-owner review, not that it should be uploaded automatically.
