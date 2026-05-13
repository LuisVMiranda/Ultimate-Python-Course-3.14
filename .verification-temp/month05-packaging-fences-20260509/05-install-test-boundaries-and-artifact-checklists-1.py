from dataclasses import dataclass


@dataclass(frozen=True)
class ArtifactChecklist:
    wheel_count: int
    sdist_count: int
    metadata_names: tuple[str, ...]
    metadata_versions: tuple[str, ...]
    unsafe_members: tuple[str, ...]
    forbidden_members: tuple[str, ...]
    install_test_recorded: bool


def review_checklist(checklist: ArtifactChecklist) -> list[str]:
    issues: list[str] = []

    if checklist.wheel_count != 1:
        issues.append("Expected exactly one pure-Python wheel for this beginner project")

    if checklist.sdist_count != 1:
        issues.append("Expected exactly one source distribution")

    if len(set(checklist.metadata_names)) != 1:
        issues.append("Artifact names do not agree")

    if len(set(checklist.metadata_versions)) != 1:
        issues.append("Artifact versions do not agree")

    if checklist.unsafe_members:
        issues.append("Unsafe archive member names found")

    if checklist.forbidden_members:
        issues.append("Private or forbidden files found")

    if not checklist.install_test_recorded:
        issues.append("Clean install-test evidence is missing")

    return issues


if __name__ == "__main__":
    demo = ArtifactChecklist(
        wheel_count=1,
        sdist_count=1,
        metadata_names=("ledger-tools", "ledger-tools"),
        metadata_versions=("0.1.0", "0.1.0"),
        unsafe_members=(),
        forbidden_members=(),
        install_test_recorded=False,
    )
    for issue in review_checklist(demo):
        print(issue)