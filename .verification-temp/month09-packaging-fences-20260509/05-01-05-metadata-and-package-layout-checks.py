from dataclasses import dataclass


FORBIDDEN_FILE_PARTS = (".env", "token", "password", "private", "customer")


@dataclass(frozen=True)
class PackageLayoutEvidence:
    metadata: dict[str, object]
    package_files: tuple[str, ...]
    documented_imports: tuple[str, ...]
    expected_data_files: tuple[str, ...]
    test_evidence: tuple[str, ...]


def target_module(entry_point: str) -> str:
    return entry_point.split(":", 1)[0].strip()


def package_root_from_module(module_name: str) -> str:
    return module_name.split(".", 1)[0]


def review_metadata_and_layout(evidence: PackageLayoutEvidence) -> list[str]:
    issues: list[str] = []
    metadata = evidence.metadata
    files = set(evidence.package_files)

    if not isinstance(metadata.get("requires-python"), str):
        issues.append("requires-python metadata is missing")

    entry_points = metadata.get("entry-points", {})
    if isinstance(entry_points, dict):
        for command, target in entry_points.items():
            if not isinstance(target, str) or ":" not in target:
                issues.append(f"{command} entry point must use module:function shape")
                continue
            module_root = package_root_from_module(target_module(target))
            if not any(path.startswith(f"src/{module_root}/") for path in files):
                issues.append(f"{command} entry point targets missing package {module_root}")

    for import_name in evidence.documented_imports:
        package_root = package_root_from_module(import_name)
        if not any(path.startswith(f"src/{package_root}/") for path in files):
            issues.append(f"Documented import {import_name} is missing from package files")

    for data_file in evidence.expected_data_files:
        if data_file not in files:
            issues.append(f"Expected package data file is missing: {data_file}")

    for path in files:
        lowered = path.lower()
        if any(part in lowered for part in FORBIDDEN_FILE_PARTS):
            issues.append(f"Forbidden file marker found: {path}")

    required_evidence = {"unit-tests", "cli-callable-tests", "metadata-checks"}
    missing_evidence = required_evidence - set(evidence.test_evidence)
    for item in sorted(missing_evidence):
        issues.append(f"Missing test evidence: {item}")

    return issues


if __name__ == "__main__":
    demo = PackageLayoutEvidence(
        metadata={
            "name": "ledger-tools",
            "requires-python": ">=3.14",
            "entry-points": {"ledger-tools": "ledger_tools.cli:main"},
        },
        package_files=(
            "src/ledger_tools/__init__.py",
            "src/ledger_tools/cli.py",
            "src/ledger_tools/templates/report.txt",
        ),
        documented_imports=("ledger_tools",),
        expected_data_files=("src/ledger_tools/templates/report.txt",),
        test_evidence=("unit-tests", "cli-callable-tests"),
    )

    for issue in review_metadata_and_layout(demo):
        print(issue)
