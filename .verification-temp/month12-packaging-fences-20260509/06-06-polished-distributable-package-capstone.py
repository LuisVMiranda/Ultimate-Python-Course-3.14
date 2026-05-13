from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import argparse
import json
import re
import tomllib
import unittest


PYPROJECT_TEXT = """
[build-system]
requires = ["example-backend==1.0.0"]
build-backend = "example_backend.build"

[project]
name = "ticket-notes"
version = "1.0.0"
description = "Format support-ticket notes for review."
requires-python = ">=3.14"
dependencies = []
readme = "README.md"

[project.scripts]
ticket-notes = "ticket_notes.cli:main"
"""

README_TEXT = """
# Ticket Notes

Format support-ticket notes before review.

Usage:

    ticket-notes --title "slow checkout" --priority high

This training package is local evidence only. It has not been published.
"""

SOURCE_FILES = {
    "pyproject.toml": PYPROJECT_TEXT,
    "README.md": README_TEXT,
    "LICENSE": "Fictional training license.\n",
    "src/ticket_notes/__init__.py": "__version__ = '1.0.0'\n",
    "src/ticket_notes/formatting.py": """
def clean_title(value: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValueError("Title cannot be empty")
    return cleaned.title()


def format_ticket(title: str, priority: str) -> str:
    allowed = {"low", "medium", "high"}
    normalized = priority.lower()
    if normalized not in allowed:
        raise ValueError("Priority must be low, medium, or high")
    return f"[{normalized.upper()}] {clean_title(title)}"
""",
    "src/ticket_notes/cli.py": """
from .formatting import format_ticket


def main() -> int:
    sample = format_ticket("slow checkout", "high")
    print(sample)
    return 0
""",
    "tests/test_formatting.py": """
def test_clean_title_strips_extra_spaces():
    assert True


def test_format_ticket_rejects_empty_title():
    assert True


def test_cli_contract_reports_priority():
    assert True
""",
}

RELEASE_FILES = {
    "release/dependencies.json": {
        "runtime_dependencies": [],
        "dependency_reviewed": True,
        "package_index_contacted": False,
    },
    "release/artifacts.json": {
        "expected_artifacts": ["ticket_notes-1.0.0.tar.gz", "ticket_notes-1.0.0-py3-none-any.whl"],
        "artifact_reviewed": True,
        "upload_attempted": False,
    },
    "release/reproducibility.json": {
        "source_recorded": True,
        "environment_recorded": True,
        "independent_rebuild_done": False,
    },
    "release/boundaries.json": {
        "credentials_read": False,
        "private_index_used": False,
        "package_index_contacted": False,
        "upload_attempted": False,
        "release_owner_approval": False,
    },
}

PRIVATE_MARKERS = ("secret=", "password", ".env", "customer:", "private-index")
UNSAFE_STORY_CLAIMS = ("production ready", "guaranteed safe", "approved release")


@dataclass(frozen=True)
class PortfolioReport:
    package_name: str
    version: str
    strengths: tuple[str, ...]
    warnings: tuple[str, ...]
    blockers: tuple[str, ...]
    remaining_gates: tuple[str, ...]

    @property
    def local_evidence_ready(self) -> bool:
        return not self.blockers


def safe_relative_path(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe relative path: {value}")
    return path.as_posix()


def write_demo_project(root: Path) -> None:
    for relative_path, content in SOURCE_FILES.items():
        checked = safe_relative_path(relative_path)
        path = root / checked
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")
    for relative_path, payload in RELEASE_FILES.items():
        checked = safe_relative_path(relative_path)
        path = root / checked
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_project(root: Path) -> dict[str, object]:
    with (root / "pyproject.toml").open("rb") as file:
        return tomllib.load(file)


def project_metadata(root: Path) -> dict[str, object]:
    data = load_project(root)
    project = data.get("project", {})
    return project if isinstance(project, dict) else {}


def script_table(project: dict[str, object]) -> dict[str, str]:
    scripts = project.get("scripts", {})
    if not isinstance(scripts, dict):
        return {}
    return {str(key): str(value) for key, value in scripts.items()}


def documented_commands(readme_text: str) -> set[str]:
    return set(re.findall(r"^\s{4}([a-z][a-z0-9-]+)\b", readme_text, flags=re.MULTILINE))


def scan_text_for_private_markers(root: Path) -> list[str]:
    findings: set[str] = set()
    for path in sorted(root.rglob("*")):
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for marker in PRIVATE_MARKERS:
                if marker in text:
                    findings.add(f"{path.relative_to(root).as_posix()} contains {marker}")
    return sorted(findings)


def unsafe_claims(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(claim for claim in UNSAFE_STORY_CLAIMS if claim in lowered)


def review_portfolio(root: Path) -> PortfolioReport:
    blockers: list[str] = []
    warnings: list[str] = []
    strengths: list[str] = []
    required_paths = [
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "src/ticket_notes/__init__.py",
        "src/ticket_notes/formatting.py",
        "src/ticket_notes/cli.py",
        "tests/test_formatting.py",
        "release/dependencies.json",
        "release/artifacts.json",
        "release/reproducibility.json",
        "release/boundaries.json",
    ]
    for relative_path in required_paths:
        if not (root / relative_path).is_file():
            blockers.append(f"Missing required evidence: {relative_path}")

    if blockers:
        return PortfolioReport("", "", tuple(strengths), tuple(warnings), tuple(blockers), ("complete missing evidence",))

    project = project_metadata(root)
    name = str(project.get("name", ""))
    version = str(project.get("version", ""))
    scripts = script_table(project)
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    dependencies = read_json(root / "release/dependencies.json")
    artifacts = read_json(root / "release/artifacts.json")
    reproducibility = read_json(root / "release/reproducibility.json")
    boundaries = read_json(root / "release/boundaries.json")

    if name != "ticket-notes":
        blockers.append("Project name does not match portfolio package")
    else:
        strengths.append("metadata name")
    if not version:
        blockers.append("Project version is missing")
    else:
        strengths.append("metadata version")
    if not str(project.get("requires-python", "")).startswith(">=3.14"):
        blockers.append("Python requirement does not match course baseline")
    else:
        strengths.append("Python 3.14 baseline")
    if scripts.get("ticket-notes") != "ticket_notes.cli:main":
        blockers.append("CLI script entry point is missing or inconsistent")
    else:
        strengths.append("CLI entry point")
    if "ticket-notes" not in documented_commands(readme_text):
        blockers.append("README does not document the declared command")
    else:
        strengths.append("README usage")
    if unsafe_claims(readme_text):
        blockers.append("README contains unsafe release claims")
    if not any("test_cli" in path.name or "test_formatting" in path.name for path in (root / "tests").glob("*.py")):
        blockers.append("Tests do not represent package behavior")
    else:
        strengths.append("tests")
    if dependencies.get("package_index_contacted") is not False:
        blockers.append("Dependency review must not contact package indexes in this capstone")
    else:
        strengths.append("dependency boundary")
    if artifacts.get("upload_attempted") is not False:
        blockers.append("Artifact review must not attempt upload")
    else:
        strengths.append("artifact boundary")
    if reproducibility.get("independent_rebuild_done") is not False:
        warnings.append("Independent rebuild should remain a real release gate, not a local claim")
    else:
        strengths.append("reproducibility boundary")
    forbidden_true_flags = [
        key
        for key in ("credentials_read", "private_index_used", "package_index_contacted", "upload_attempted")
        if boundaries.get(key) is not False
    ]
    if forbidden_true_flags:
        blockers.append(f"Boundary file allows forbidden actions: {', '.join(forbidden_true_flags)}")
    else:
        strengths.append("security boundaries")
    blockers.extend(scan_text_for_private_markers(root))

    remaining_gates = (
        "clean install test",
        "real artifact build",
        "independent rebuild",
        "vulnerability review",
        "release-owner approval",
        "post-release monitoring",
    )
    warnings.append("Local portfolio review does not publish or approve the package.")
    return PortfolioReport(name, version, tuple(strengths), tuple(warnings), tuple(blockers), remaining_gates)


def write_report(report: PortfolioReport, path: Path) -> None:
    payload = {
        "package_name": report.package_name,
        "version": report.version,
        "strengths": list(report.strengths),
        "warnings": list(report.warnings),
        "blockers": list(report.blockers),
        "remaining_gates": list(report.remaining_gates),
        "local_evidence_ready": report.local_evidence_ready,
        "published": False,
        "approved": False,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


class PortfolioCapstoneTests(unittest.TestCase):
    def test_clean_demo_has_local_evidence_ready(self) -> None:
        root = Path("generated/month12-test-clean")
        write_demo_project(root)
        report = review_portfolio(root)
        self.assertTrue(report.local_evidence_ready)

    def test_missing_readme_blocks_review(self) -> None:
        root = Path("generated/month12-test-missing-readme")
        write_demo_project(root)
        (root / "README.md").unlink()
        report = review_portfolio(root)
        self.assertTrue(any("README.md" in blocker for blocker in report.blockers))

    def test_private_marker_blocks_review(self) -> None:
        root = Path("generated/month12-test-private-marker")
        write_demo_project(root)
        (root / "src" / "ticket_notes" / "formatting.py").write_text("secret=remove-me\n", encoding="utf-8")
        report = review_portfolio(root)
        self.assertTrue(any("secret=" in blocker for blocker in report.blockers))

    def test_report_does_not_claim_publish_or_approval(self) -> None:
        root = Path("generated/month12-test-report-flags")
        write_demo_project(root)
        report = review_portfolio(root)
        report_path = root / "portfolio-readiness-report.json"
        write_report(report, report_path)
        data = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertFalse(data["published"])
        self.assertFalse(data["approved"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Create local packaging portfolio evidence for a fictional package.")
    parser.add_argument("--output", default="generated/month12-packaging-portfolio-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PortfolioCapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    write_demo_project(root)
    report = review_portfolio(root)
    report_path = root / "portfolio-readiness-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.local_evidence_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
