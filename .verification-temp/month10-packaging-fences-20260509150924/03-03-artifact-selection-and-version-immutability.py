from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re


ARTIFACT_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9_.-]+)-(?P<version>[0-9][A-Za-z0-9_.!+]*)"
)


@dataclass(frozen=True)
class ArtifactPlan:
    project_name: str
    intended_version: str
    files: tuple[str, ...]
    previously_released_versions: tuple[str, ...]
    reviewer: str


PLAN = ArtifactPlan(
    project_name="ledger-tools",
    intended_version="1.4.0",
    files=(
        "ledger_tools-1.4.0-py3-none-any.whl",
        "ledger_tools-1.4.0.tar.gz",
    ),
    previously_released_versions=("1.2.0", "1.3.0"),
    reviewer="release-owner",
)


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def artifact_kind(filename: str) -> str:
    if filename.endswith(".whl"):
        return "wheel"
    if filename.endswith(".tar.gz"):
        return "source-distribution"
    return "unknown"


def parse_artifact_version(filename: str) -> str:
    if filename.endswith(".whl"):
        parts = filename.split("-")
        return parts[1] if len(parts) >= 2 else ""
    if filename.endswith(".tar.gz"):
        stem = filename.removesuffix(".tar.gz")
        parts = stem.rsplit("-", 1)
        return parts[1] if len(parts) == 2 else ""
    match = ARTIFACT_PATTERN.match(filename)
    return match.group("version") if match else ""


def review_artifacts(plan: ArtifactPlan) -> dict[str, object]:
    issues: list[str] = []
    kinds = {artifact_kind(filename) for filename in plan.files}
    versions = {parse_artifact_version(filename) for filename in plan.files}

    if "wheel" not in kinds:
        issues.append("Wheel artifact is missing")
    if "source-distribution" not in kinds:
        issues.append("Source distribution artifact is missing")
    if "" in versions:
        issues.append("At least one artifact filename did not expose a version")
    if versions != {plan.intended_version}:
        issues.append("Artifact versions do not all match the intended version")
    if plan.intended_version in plan.previously_released_versions:
        issues.append("Intended version already appears in release history")
    if not plan.reviewer.strip():
        issues.append("Release reviewer is missing")

    return {
        "project": normalize_name(plan.project_name),
        "intended_version": plan.intended_version,
        "artifact_files": list(plan.files),
        "artifact_kinds": sorted(kinds),
        "detected_versions": sorted(versions),
        "previously_released_versions": list(plan.previously_released_versions),
        "reviewer": plan.reviewer,
        "issues": issues,
        "ready_for_upload_review": not issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local artifact/version report.")
    parser.add_argument("--output", default="generated/month10-artifact-selection/report.json")
    args = parser.parse_args()

    report = review_artifacts(PLAN)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["ready_for_upload_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())