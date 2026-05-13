from dataclasses import dataclass


@dataclass(frozen=True)
class PackageTestEvidence:
    source_tests_passed: bool
    installed_import_test_recorded: bool
    cli_entry_point_tested: bool
    metadata_checked: bool
    package_data_checked: bool
    no_network_required: bool


def review_package_test_plan(evidence: PackageTestEvidence) -> list[str]:
    issues: list[str] = []

    if not evidence.source_tests_passed:
        issues.append("Source-tree tests must pass before package testing is meaningful")

    if not evidence.installed_import_test_recorded:
        issues.append("Installed import behavior still needs evidence")

    if not evidence.cli_entry_point_tested:
        issues.append("CLI entry-point behavior still needs a local test")

    if not evidence.metadata_checked:
        issues.append("Package metadata still needs review")

    if not evidence.package_data_checked:
        issues.append("Included package files still need review")

    if not evidence.no_network_required:
        issues.append("Package test workflow should not require package-index access")

    return issues


if __name__ == "__main__":
    demo = PackageTestEvidence(
        source_tests_passed=True,
        installed_import_test_recorded=False,
        cli_entry_point_tested=True,
        metadata_checked=True,
        package_data_checked=False,
        no_network_required=True,
    )

    for issue in review_package_test_plan(demo):
        print(issue)
