from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class ImportPathEvidence:
    import_package: str
    repository_root: PurePosixPath
    package_source_path: PurePosixPath
    observed_path_order: tuple[PurePosixPath, ...]


def review_import_shadowing(evidence: ImportPathEvidence) -> list[str]:
    issues: list[str] = []

    try:
        root_index = evidence.observed_path_order.index(evidence.repository_root)
    except ValueError:
        root_index = -1

    try:
        package_index = evidence.observed_path_order.index(evidence.package_source_path)
    except ValueError:
        package_index = -1

    if root_index == -1:
        issues.append("Repository root was not recorded in path evidence")

    if package_index == -1:
        issues.append("Package source path was not recorded in path evidence")

    if root_index != -1 and package_index != -1 and root_index < package_index:
        issues.append(f"{evidence.import_package} may be shadowed by repository-root imports")

    if "src" not in evidence.package_source_path.parts:
        issues.append("Package source path does not look like src layout")

    return issues


if __name__ == "__main__":
    demo = ImportPathEvidence(
        import_package="ledger_tools",
        repository_root=PurePosixPath("demo_project"),
        package_source_path=PurePosixPath("demo_project/src/ledger_tools"),
        observed_path_order=(
            PurePosixPath("demo_project"),
            PurePosixPath("demo_project/src/ledger_tools"),
        ),
    )

    for issue in review_import_shadowing(demo):
        print(issue)
