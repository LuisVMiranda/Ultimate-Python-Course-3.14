from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleaseEvidence:
    package_name: str
    version: str
    has_wheel: bool
    has_source_distribution: bool
    tests_passed: bool
    docs_reviewed: bool
    artifact_reviewed: bool
    index_target: str
    release_owner: str
    private_markers: tuple[str, ...]


EVIDENCE = ReleaseEvidence(
    package_name="ledger-tools",
    version="1.4.0",
    has_wheel=True,
    has_source_distribution=True,
    tests_passed=True,
    docs_reviewed=True,
    artifact_reviewed=False,
    index_target="testpypi",
    release_owner="packaging-maintainer",
    private_markers=(),
)


def checklist_items(evidence: ReleaseEvidence) -> tuple[dict[str, object], ...]:
    return (
        {
            "name": "package identity",
            "passed": bool(evidence.package_name and evidence.version),
            "blocks_publish": True,
            "detail": "Package name and version are recorded.",
        },
        {
            "name": "artifact pair",
            "passed": evidence.has_wheel and evidence.has_source_distribution,
            "blocks_publish": True,
            "detail": "Wheel and source distribution are both planned.",
        },
        {
            "name": "local tests",
            "passed": evidence.tests_passed,
            "blocks_publish": True,
            "detail": "Local package tests passed.",
        },
        {
            "name": "documentation",
            "passed": evidence.docs_reviewed,
            "blocks_publish": True,
            "detail": "README and release notes were reviewed.",
        },
        {
            "name": "artifact inspection",
            "passed": evidence.artifact_reviewed,
            "blocks_publish": True,
            "detail": "Planned files were inspected before upload.",
        },
        {
            "name": "index target",
            "passed": evidence.index_target in {"testpypi", "pypi"},
            "blocks_publish": True,
            "detail": f"Target index is {evidence.index_target}.",
        },
        {
            "name": "release owner",
            "passed": bool(evidence.release_owner.strip()),
            "blocks_publish": True,
            "detail": "Release owner is recorded.",
        },
        {
            "name": "private marker scan",
            "passed": not evidence.private_markers,
            "blocks_publish": True,
            "detail": "No private markers were found in local evidence.",
        },
    )


def build_checklist_report(evidence: ReleaseEvidence) -> dict[str, object]:
    items = checklist_items(evidence)
    blocking_failures = [
        item["name"]
        for item in items
        if item["blocks_publish"] and not item["passed"]
    ]
    return {
        "package_name": evidence.package_name,
        "version": evidence.version,
        "index_target": evidence.index_target,
        "items": list(items),
        "blocking_failures": blocking_failures,
        "ready_for_release_owner_decision": not blocking_failures,
        "live_publish_attempted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local dry-run publish checklist.")
    parser.add_argument("--output", default="generated/month10-dry-run-checklist/report.json")
    args = parser.parse_args()

    report = build_checklist_report(EVIDENCE)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())