from __future__ import annotations

import json
import platform
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


SUPPORTED_SYSTEMS = {"Windows", "Linux"}
MAX_FILES_TO_SCAN = 200


@dataclass(frozen=True)
class PlatformFacts:
    system: str
    python_version: str
    python_executable_name: str
    git_available: bool


@dataclass(frozen=True)
class WorkspaceEvidence:
    status: str
    scanned_files: int
    markdown_files: int
    python_files: int
    warning: str = ""


@dataclass(frozen=True)
class UtilityReport:
    platform: PlatformFacts
    workspace: WorkspaceEvidence
    report_schema_version: int = 1


def collect_platform_facts() -> PlatformFacts:
    return PlatformFacts(
        system=platform.system() or "Unknown",
        python_version=platform.python_version(),
        python_executable_name=Path(sys.executable).name,
        git_available=shutil.which("git") is not None,
    )


def validate_workspace(path: Path) -> Path:
    workspace = path.resolve()
    if not workspace.exists():
        raise ValueError("workspace does not exist")
    if not workspace.is_dir():
        raise ValueError("workspace must be a directory")
    if workspace.anchor == str(workspace):
        raise ValueError("refusing to scan a filesystem root")
    return workspace


def inspect_workspace(workspace: Path, max_files: int = MAX_FILES_TO_SCAN) -> WorkspaceEvidence:
    root = validate_workspace(workspace)
    scanned = 0
    markdown = 0
    python = 0

    for item in root.rglob("*"):
        if not item.is_file():
            continue
        scanned += 1
        suffix = item.suffix.lower()
        if suffix == ".md":
            markdown += 1
        elif suffix == ".py":
            python += 1
        if scanned >= max_files:
            return WorkspaceEvidence(
                status="partial",
                scanned_files=scanned,
                markdown_files=markdown,
                python_files=python,
                warning="scan limit reached",
            )

    return WorkspaceEvidence(
        status="complete",
        scanned_files=scanned,
        markdown_files=markdown,
        python_files=python,
    )


def build_report(workspace: Path, facts: PlatformFacts | None = None) -> UtilityReport:
    safe_facts = collect_platform_facts() if facts is None else facts
    if safe_facts.system not in SUPPORTED_SYSTEMS:
        evidence = WorkspaceEvidence(
            status="blocked",
            scanned_files=0,
            markdown_files=0,
            python_files=0,
            warning=f"unsupported system: {safe_facts.system}",
        )
        return UtilityReport(platform=safe_facts, workspace=evidence)
    return UtilityReport(platform=safe_facts, workspace=inspect_workspace(workspace))


def write_report(report: UtilityReport, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(asdict(report), indent=2, sort_keys=True),
        encoding="utf-8",
        newline="\n",
    )
    return output_path


class WindowsLinuxUtilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "month10-utility"
        self.workspace.mkdir(parents=True, exist_ok=True)
        (self.workspace / "README.md").write_text("# Demo\n", encoding="utf-8", newline="\n")
        (self.workspace / "tool.py").write_text("print('demo')\n", encoding="utf-8", newline="\n")

    def test_linux_report_counts_files(self) -> None:
        facts = PlatformFacts("Linux", "3.14.4", "python", git_available=False)
        report = build_report(self.workspace, facts)

        self.assertEqual(report.workspace.status, "complete")
        self.assertEqual(report.workspace.markdown_files, 1)
        self.assertEqual(report.workspace.python_files, 1)

    def test_windows_report_uses_same_core_logic(self) -> None:
        facts = PlatformFacts("Windows", "3.14.4", "python.exe", git_available=True)
        report = build_report(self.workspace, facts)

        self.assertEqual(report.platform.system, "Windows")
        self.assertEqual(report.workspace.scanned_files, 2)
        self.assertTrue(report.platform.git_available)

    def test_unsupported_system_blocks_scan(self) -> None:
        facts = PlatformFacts("Plan9", "3.14.4", "python", git_available=False)
        report = build_report(self.workspace, facts)

        self.assertEqual(report.workspace.status, "blocked")
        self.assertEqual(report.workspace.scanned_files, 0)
        self.assertIn("unsupported", report.workspace.warning)

    def test_write_report_uses_json_contract(self) -> None:
        facts = PlatformFacts("Linux", "3.14.4", "python", git_available=False)
        report = build_report(self.workspace, facts)
        report_path = write_report(report, self.workspace / "reports" / "workspace-report.json")
        loaded = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(loaded["report_schema_version"], 1)
        self.assertEqual(loaded["platform"]["system"], "Linux")
        self.assertEqual(loaded["workspace"]["status"], "complete")


if __name__ == "__main__":
    unittest.main()
