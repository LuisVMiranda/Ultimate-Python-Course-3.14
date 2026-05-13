from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import argparse
import io
import json
import re
import tomllib
import unittest


PYPROJECT_TEXT = """
[project]
name = "ledger-tools"
version = "0.9.0"
requires-python = ">=3.14"
dependencies = []

[project.scripts]
ledger-tools = "ledger_tools.cli:main"
"""

PACKAGE_FILES = (
    "src/ledger_tools/__init__.py",
    "src/ledger_tools/cli.py",
    "src/ledger_tools/reports.py",
    "src/ledger_tools/templates/report.txt",
)

TEST_EVIDENCE = {
    "source_tests_passed": True,
    "cli_callable_tests_passed": True,
    "metadata_checks_passed": True,
    "installed_import_test_recorded": False,
    "artifact_inspection_recorded": False,
}

FORBIDDEN_MARKERS = (".env", "token", "password", "private-index", "customer:")


@dataclass(frozen=True)
class PackageTestReport:
    missing_python_requirement: bool
    missing_version: bool
    missing_source_tests: bool
    missing_installed_import_test: bool
    missing_artifact_inspection: bool
    source_layout_risks: tuple[str, ...]
    name_issues: tuple[str, ...]
    entry_point_issues: tuple[str, ...]
    cli_callable_issues: tuple[str, ...]
    missing_package_files: tuple[str, ...]
    forbidden_markers: tuple[str, ...]

    @property
    def ready_for_deeper_release_gates(self) -> bool:
        return not (
            self.missing_python_requirement
            or self.missing_version
            or self.missing_source_tests
            or self.source_layout_risks
            or self.name_issues
            or self.entry_point_issues
            or self.cli_callable_issues
            or self.missing_package_files
            or self.forbidden_markers
        )


def normalize_distribution_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def is_valid_import_name(name: str) -> bool:
    return all(part.isidentifier() for part in name.split("."))


def cli_main(argv: list[str] | None = None, writer: Callable[[str], object] = print) -> int:
    parser = argparse.ArgumentParser(prog="ledger-tools")
    parser.add_argument("amount", help="Fictional amount label for report testing.")
    args = parser.parse_args(argv)
    amount = args.amount.strip()
    if not amount:
        writer("Amount label cannot be empty.")
        return 2
    writer(f"ledger amount: {amount}")
    return 0


def create_demo_files(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(PYPROJECT_TEXT.strip() + "\n", encoding="utf-8")
    (root / "package-files.json").write_text(json.dumps(list(PACKAGE_FILES), indent=2), encoding="utf-8")
    (root / "test-evidence.json").write_text(json.dumps(TEST_EVIDENCE, indent=2), encoding="utf-8")


def load_pyproject(root: Path) -> dict:
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def load_json_object(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_json_strings(path: Path) -> tuple[str, ...]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return ()
    return tuple(item for item in data if isinstance(item, str))


def review_source_layout(files: tuple[str, ...], import_package: str) -> tuple[str, ...]:
    issues: list[str] = []
    package_prefix = f"src/{import_package}/"
    if not any(path.startswith(package_prefix) for path in files):
        issues.append(f"{import_package} package files are not under src/")
    if any(path.startswith(f"{import_package}/") for path in files):
        issues.append(f"{import_package} also appears at repository root")
    return tuple(issues)


def review_names(distribution_name: str, documented_install: str, documented_imports: tuple[str, ...]) -> tuple[str, ...]:
    issues: list[str] = []
    if normalize_distribution_name(distribution_name) != normalize_distribution_name(documented_install):
        issues.append("Documented install name does not match distribution metadata")
    for import_name in documented_imports:
        if not is_valid_import_name(import_name):
            issues.append(f"Invalid documented import name: {import_name}")
    return tuple(issues)


def review_entry_points(scripts: dict[str, object], files: tuple[str, ...]) -> tuple[str, ...]:
    issues: list[str] = []
    file_set = set(files)
    for command, target in scripts.items():
        if not isinstance(target, str) or ":" not in target:
            issues.append(f"{command} must target module:function")
            continue
        module_name, function_name = target.split(":", 1)
        module_path = "src/" + module_name.replace(".", "/") + ".py"
        if module_path not in file_set:
            issues.append(f"{command} targets missing module {module_name}")
        if not function_name.isidentifier():
            issues.append(f"{command} targets invalid function name {function_name}")
    return tuple(issues)


def review_cli_callable() -> tuple[str, ...]:
    issues: list[str] = []
    output = io.StringIO()
    code = cli_main(["42.00"], writer=lambda text: output.write(text + "\n"))
    if code != 0:
        issues.append("CLI callable did not return success for valid input")
    if "42.00" not in output.getvalue():
        issues.append("CLI callable output did not include the input amount")

    blank_output = io.StringIO()
    blank_code = cli_main(["   "], writer=lambda text: blank_output.write(text + "\n"))
    if blank_code == 0:
        issues.append("CLI callable accepted blank input")
    return tuple(issues)


def scan_forbidden_markers(root: Path) -> tuple[str, ...]:
    combined = ""
    for path in (root / "pyproject.toml", root / "package-files.json", root / "test-evidence.json"):
        if path.exists():
            combined += path.read_text(encoding="utf-8").lower()
    return tuple(marker for marker in FORBIDDEN_MARKERS if marker.lower() in combined)


def build_package_test_report(root: Path) -> PackageTestReport:
    data = load_pyproject(root)
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    files = load_json_strings(root / "package-files.json")
    evidence = load_json_object(root / "test-evidence.json")
    distribution_name = str(project.get("name", ""))
    import_package = "ledger_tools"

    required_files = (
        "src/ledger_tools/__init__.py",
        "src/ledger_tools/cli.py",
        "src/ledger_tools/templates/report.txt",
    )

    return PackageTestReport(
        missing_python_requirement=not isinstance(project.get("requires-python"), str),
        missing_version=not isinstance(project.get("version"), str),
        missing_source_tests=evidence.get("source_tests_passed") is not True,
        missing_installed_import_test=evidence.get("installed_import_test_recorded") is not True,
        missing_artifact_inspection=evidence.get("artifact_inspection_recorded") is not True,
        source_layout_risks=review_source_layout(files, import_package),
        name_issues=review_names(distribution_name, "ledger_tools", ("ledger_tools",)),
        entry_point_issues=review_entry_points(scripts if isinstance(scripts, dict) else {}, files),
        cli_callable_issues=review_cli_callable(),
        missing_package_files=tuple(path for path in required_files if path not in files),
        forbidden_markers=scan_forbidden_markers(root),
    )


def write_report(report: PackageTestReport, path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "missing_python_requirement": report.missing_python_requirement,
                "missing_version": report.missing_version,
                "missing_source_tests": report.missing_source_tests,
                "missing_installed_import_test": report.missing_installed_import_test,
                "missing_artifact_inspection": report.missing_artifact_inspection,
                "source_layout_risks": list(report.source_layout_risks),
                "name_issues": list(report.name_issues),
                "entry_point_issues": list(report.entry_point_issues),
                "cli_callable_issues": list(report.cli_callable_issues),
                "missing_package_files": list(report.missing_package_files),
                "forbidden_markers": list(report.forbidden_markers),
                "ready_for_deeper_release_gates": report.ready_for_deeper_release_gates,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


class PackageTestSuiteTests(unittest.TestCase):
    def test_clean_demo_is_ready_for_deeper_gates(self) -> None:
        root = Path("generated/month09-clean-package-test")
        create_demo_files(root)
        report = build_package_test_report(root)
        self.assertTrue(report.ready_for_deeper_release_gates)

    def test_missing_cli_module_blocks_report(self) -> None:
        root = Path("generated/month09-missing-cli-test")
        create_demo_files(root)
        files = [path for path in PACKAGE_FILES if path != "src/ledger_tools/cli.py"]
        (root / "package-files.json").write_text(json.dumps(files, indent=2), encoding="utf-8")
        report = build_package_test_report(root)
        self.assertIn("ledger-tools targets missing module ledger_tools.cli", report.entry_point_issues)
        self.assertFalse(report.ready_for_deeper_release_gates)

    def test_forbidden_marker_blocks_report(self) -> None:
        root = Path("generated/month09-private-marker-test")
        create_demo_files(root)
        files = list(PACKAGE_FILES) + ["src/ledger_tools/.env"]
        (root / "package-files.json").write_text(json.dumps(files, indent=2), encoding="utf-8")
        report = build_package_test_report(root)
        self.assertIn(".env", report.forbidden_markers)
        self.assertFalse(report.ready_for_deeper_release_gates)

    def test_blank_cli_input_is_rejected(self) -> None:
        output = io.StringIO()
        code = cli_main(["   "], writer=lambda text: output.write(text + "\n"))
        self.assertEqual(2, code)
        self.assertIn("cannot be empty", output.getvalue())


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local package test-suite report.")
    parser.add_argument("--output", default="generated/month09-package-test-suite")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PackageTestSuiteTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    create_demo_files(root)
    report = build_package_test_report(root)
    report_path = root / "package-test-suite-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.ready_for_deeper_release_gates else 1


if __name__ == "__main__":
    raise SystemExit(main())
