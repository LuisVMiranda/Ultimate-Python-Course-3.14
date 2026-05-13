from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
import argparse
import json
import re
import tomllib
import unittest


REQUIRED_SECTIONS = (
    "# Ledger Tools",
    "## Purpose",
    "## Requirements",
    "## Installation",
    "## Quickstart",
    "## Troubleshooting",
    "## Support",
    "## Changelog",
)
REQUIRED_URL_KEYS = ("Source", "Documentation", "Issues", "Changelog")
FENCE = "`" * 3
COMMAND_BLOCK_PATTERN = re.compile(rf"{FENCE}(?:console|bash|powershell)\n(?P<body>.*?){FENCE}", re.DOTALL)
FORBIDDEN_MARKERS = ("token", "password", ".env", "private-index", "customer:", "C:\\Users\\")


@dataclass(frozen=True)
class DocumentationReport:
    missing_sections: tuple[str, ...]
    script_names: tuple[str, ...]
    documented_commands: tuple[str, ...]
    unknown_documented_commands: tuple[str, ...]
    missing_url_keys: tuple[str, ...]
    unsafe_url_keys: tuple[str, ...]
    forbidden_markers: tuple[str, ...]

    @property
    def ready_for_release_review(self) -> bool:
        return not (
            self.missing_sections
            or self.unknown_documented_commands
            or self.missing_url_keys
            or self.unsafe_url_keys
            or self.forbidden_markers
        )


def create_demo_files(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.7.0'\n"
        "requires-python = '>=3.14'\n\n"
        "[project.scripts]\n"
        "ledger-tools = 'ledger_tools.cli:main'\n\n"
        "[project.urls]\n"
        "Source = 'https://example.com/ledger-tools/source'\n"
        "Documentation = 'https://example.com/ledger-tools/docs'\n"
        "Issues = 'https://example.com/ledger-tools/issues'\n"
        "Changelog = 'https://example.com/ledger-tools/changelog'\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        "# Ledger Tools\n\n"
        "## Purpose\n\n"
        "Review fictional ledger CSV exports before reconciliation.\n\n"
        "## Requirements\n\n"
        "- Python 3.14 or later.\n"
        "- Fictional sample CSV files only.\n\n"
        "## Installation\n\n"
        "Use a virtual environment, then install the local practice project.\n\n"
        f"{FENCE}console\n"
        "python -m pip install -e .\n"
        f"{FENCE}\n\n"
        "## Quickstart\n\n"
        f"{FENCE}console\n"
        "ledger-tools review examples/sample-ledger.csv\n"
        f"{FENCE}\n\n"
        "Expected result: row counts, total amounts, and validation warnings.\n\n"
        "## Troubleshooting\n\n"
        "Check your Python version, command, expected result, actual result, and minimal sample.\n\n"
        "## Support\n\n"
        "Open an issue with redacted output only. Do not paste secrets or real customer data.\n\n"
        "## Changelog\n\n"
        "See the changelog link in project metadata for release notes.\n",
        encoding="utf-8",
    )


def read_project_metadata(pyproject_path: Path) -> tuple[set[str], dict[str, str]]:
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    scripts = project.get("scripts", {}) if isinstance(project, dict) else {}
    urls = project.get("urls", {}) if isinstance(project, dict) else {}
    script_names = {name for name in scripts if isinstance(name, str)} if isinstance(scripts, dict) else set()
    url_map = {key: value for key, value in urls.items() if isinstance(key, str) and isinstance(value, str)} if isinstance(urls, dict) else {}
    return script_names, url_map


def extract_documented_command_names(readme_text: str) -> set[str]:
    names: set[str] = set()
    for match in COMMAND_BLOCK_PATTERN.finditer(readme_text):
        for line in match.group("body").splitlines():
            parts = line.strip().split()
            if parts:
                names.add(parts[0])
    return names


def public_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def review_documentation(root: Path) -> DocumentationReport:
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    script_names, urls = read_project_metadata(root / "pyproject.toml")
    documented_commands = extract_documented_command_names(readme_text)

    missing_sections = tuple(section for section in REQUIRED_SECTIONS if section not in readme_text)
    unknown_commands = tuple(sorted(command for command in documented_commands if command not in script_names and command != "python"))
    missing_urls = tuple(key for key in REQUIRED_URL_KEYS if key not in urls)
    unsafe_urls = tuple(sorted(key for key, value in urls.items() if not public_http_url(value)))
    forbidden = tuple(marker for marker in FORBIDDEN_MARKERS if marker.lower() in readme_text.lower())

    return DocumentationReport(
        missing_sections=missing_sections,
        script_names=tuple(sorted(script_names)),
        documented_commands=tuple(sorted(documented_commands)),
        unknown_documented_commands=unknown_commands,
        missing_url_keys=missing_urls,
        unsafe_url_keys=unsafe_urls,
        forbidden_markers=forbidden,
    )


def write_report(report: DocumentationReport, path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "missing_sections": list(report.missing_sections),
                "script_names": list(report.script_names),
                "documented_commands": list(report.documented_commands),
                "unknown_documented_commands": list(report.unknown_documented_commands),
                "missing_url_keys": list(report.missing_url_keys),
                "unsafe_url_keys": list(report.unsafe_url_keys),
                "forbidden_markers": list(report.forbidden_markers),
                "ready_for_release_review": report.ready_for_release_review,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


class DocumentationCapstoneTests(unittest.TestCase):
    def test_public_http_url_rejects_local_file_paths(self) -> None:
        self.assertFalse(public_http_url("C:\\Users\\Admin\\docs"))
        self.assertTrue(public_http_url("https://example.com/docs"))

    def test_unknown_command_detection_allows_python_installer(self) -> None:
        root = Path("generated/month07-readme-test")
        create_demo_files(root)
        report = review_documentation(root)
        self.assertEqual((), report.unknown_documented_commands)

    def test_missing_support_section_blocks_readiness(self) -> None:
        root = Path("generated/month07-missing-support-test")
        create_demo_files(root)
        readme = root / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("## Support", "## Help"), encoding="utf-8")
        report = review_documentation(root)
        self.assertIn("## Support", report.missing_sections)
        self.assertFalse(report.ready_for_release_review)


def main() -> int:
    parser = argparse.ArgumentParser(description="Review package README readiness.")
    parser.add_argument("--output", default="generated/month07-user-ready-readme")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(DocumentationCapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    root = Path(args.output)
    create_demo_files(root)
    report = review_documentation(root)
    report_path = root / "documentation-report.json"
    write_report(report, report_path)
    print(f"Wrote {report_path}")
    return 0 if report.ready_for_release_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
