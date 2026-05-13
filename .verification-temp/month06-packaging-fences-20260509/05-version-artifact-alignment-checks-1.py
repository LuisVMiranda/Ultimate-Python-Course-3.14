from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArtifactVersionEvidence:
    planned_version: str
    wheel_versions: tuple[str, ...]
    sdist_versions: tuple[str, ...]
    issues: tuple[str, ...]


def wheel_version_from_name(path: Path) -> str | None:
    parts = path.name.split("-")
    if len(parts) < 2 or not path.name.endswith(".whl"):
        return None
    return parts[1]


def sdist_version_from_name(path: Path, distribution_name: str) -> str | None:
    prefix = distribution_name.replace("-", "_") + "-"
    suffix = ".tar.gz"
    if not path.name.startswith(prefix) or not path.name.endswith(suffix):
        return None
    return path.name[len(prefix) : -len(suffix)]


def review_artifact_versions(
    artifacts: list[Path],
    distribution_name: str,
    planned_version: str,
) -> ArtifactVersionEvidence:
    wheel_versions: list[str] = []
    sdist_versions: list[str] = []
    issues: list[str] = []

    for artifact in artifacts:
        if artifact.name.endswith(".whl"):
            version = wheel_version_from_name(artifact)
            if version:
                wheel_versions.append(version)
        elif artifact.name.endswith(".tar.gz"):
            version = sdist_version_from_name(artifact, distribution_name)
            if version:
                sdist_versions.append(version)

    if len(wheel_versions) != 1:
        issues.append("Expected exactly one wheel version")
    if len(sdist_versions) != 1:
        issues.append("Expected exactly one sdist version")

    all_versions = wheel_versions + sdist_versions
    if any(version != planned_version for version in all_versions):
        issues.append("Artifact version does not match planned version")

    return ArtifactVersionEvidence(
        planned_version=planned_version,
        wheel_versions=tuple(wheel_versions),
        sdist_versions=tuple(sdist_versions),
        issues=tuple(issues),
    )


if __name__ == "__main__":
    artifacts = [
        Path("dist/ledger_tools-0.6.0-py3-none-any.whl"),
        Path("dist/ledger_tools-0.6.0.tar.gz"),
    ]
    print(review_artifact_versions(artifacts, "ledger-tools", "0.6.0"))