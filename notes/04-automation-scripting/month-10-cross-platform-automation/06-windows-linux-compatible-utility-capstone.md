# Windows/Linux Compatible Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small utility that behaves predictably on Windows and Linux.
- Validate workspace paths before scanning files.
- Collect safe platform and tool-availability facts.
- Write a portable JSON report.
- Test supported, unsupported, and report-writing behavior.

## 🧠 Layman Explanation

This capstone is a careful workspace inspector. It looks at an approved folder, counts a few safe file facts, records what kind of machine it is running on, and writes a report that another teammate can read.

> Key mental model: a portable utility should inspect carefully, report consistently, and avoid depending on one shell or one computer.

## 🌍 Why This Matters

Teams often need small scripts that run on both office laptops and Linux automation runners. A workspace inspector can support audits, handoffs, release checks, and support tickets. If it is portable, a teammate can run it without rewriting paths, changing shells, or installing a heavy framework.

This capstone uses the Automation and Scripting Agent's safe-rerun mindset, the Cybersecurity Agent's privacy review for local paths and environment details, the Testing and Quality Agent's fake-facts strategy, and the Performance Agent's bounded filesystem scan.

## 📚 Concept Walkthrough

| Component | Responsibility | Review Question |
|---|---|---|
| `PlatformFacts` | Stores safe OS and tool facts | Does it avoid private details? |
| `validate_workspace` | Confirms the approved folder | Can it avoid accidental root scans? |
| `inspect_workspace` | Counts bounded file evidence | Does it avoid reading private contents? |
| `build_report` | Combines facts and evidence | Is the report stable across platforms? |
| `UtilityTests` | Proves platform branches | Can tests run on any current OS? |

## 💻 Code Example

```python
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
```

The utility does not read file contents during inspection. It counts safe metadata and writes a report contract that can be reviewed or attached to a support ticket.

## ⚠️ Common Mistakes

- Scanning an entire drive or home folder by accident.
- Reading file contents when counts and metadata are enough.
- Using `ls`, `dir`, `find`, or shell pipelines instead of `pathlib`.
- Failing unsupported systems deep inside the scan.
- Writing platform reports that expose usernames, hostnames, or absolute private folders.

## 💡 Reminder

The safest cross-platform utility has a small input boundary, a bounded scan, and a stable output contract.

## 🧼 Clean-Code Lens

- Keep platform collection, validation, scanning, report building, and report writing separate.
- Use injected `PlatformFacts` for tests.
- Store a `report_schema_version` so future reports can evolve safely.
- Bound scans to avoid slow automation runs.
- Avoid reading private file contents unless the tool's purpose absolutely requires it.

## 🧪 Practice Tasks

1. Add a `text_files` count for `.txt` files.
2. Add a test that sets `max_files=1` and expects `status="partial"`.
3. Change `write_report` so it validates that the output path stays inside the workspace.
4. Add a safe display path instead of storing an absolute workspace path.
5. Write a short README snippet explaining how a teammate should run the utility on Windows and Linux.

## ✅ Knowledge Check

1. Why does the capstone reject filesystem roots?
2. Why does `build_report` accept optional `PlatformFacts`?
3. What makes the unsupported-system behavior safer than a crash?
4. Why does the scan count files instead of reading file contents?
5. Why does the report include a schema version?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: PlatformFacts, validate_workspace, bounded rglob, UtilityReport
  WATCH: root scans, private contents, shell commands, absolute path leaks
  REVIEW: Windows fake facts, Linux fake facts, unsupported branch, JSON contract
END
```

## 🔗 Resources

- [Official Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `shutil` documentation](https://docs.python.org/3.14/library/shutil.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Portable utilities make platform differences explicit and testable.
- Bounded scans protect performance and privacy.
- JSON reports are useful when their schema, encoding, and contents are stable.
