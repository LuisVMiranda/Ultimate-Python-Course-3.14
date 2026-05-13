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