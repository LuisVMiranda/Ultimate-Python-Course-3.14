from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleasePolicy:
    project_name: str
    trusted_publisher_configured: bool
    workflow_name: str
    workflow_has_publish_only_purpose: bool
    release_owner: str
    reviewer_count: int
    accepts_third_party_publish_changes: bool
    stores_long_lived_upload_secret: bool
    private_markers_found: tuple[str, ...]


POLICY = ReleasePolicy(
    project_name="ledger-tools",
    trusted_publisher_configured=True,
    workflow_name="release.yml",
    workflow_has_publish_only_purpose=True,
    release_owner="packaging-maintainer",
    reviewer_count=2,
    accepts_third_party_publish_changes=False,
    stores_long_lived_upload_secret=False,
    private_markers_found=(),
)


def review_policy(policy: ReleasePolicy) -> dict[str, object]:
    issues: list[str] = []
    warnings: list[str] = []

    if not policy.trusted_publisher_configured and not policy.stores_long_lived_upload_secret:
        issues.append("No publishing authentication path is documented")
    if policy.stores_long_lived_upload_secret:
        warnings.append("Long-lived upload secret requires stricter rotation and storage review")
    if policy.workflow_name != "release.yml":
        warnings.append("Publish workflow should be easy to identify during review")
    if not policy.workflow_has_publish_only_purpose:
        issues.append("Publish authority is mixed with unrelated workflow duties")
    if not policy.release_owner.strip():
        issues.append("Release owner is missing")
    if policy.reviewer_count < 2:
        issues.append("At least two reviewers should approve a public release")
    if policy.accepts_third_party_publish_changes:
        issues.append("Untrusted publish-workflow changes must not be auto-approved")
    if policy.private_markers_found:
        issues.append("Private markers were found in release policy evidence")

    return {
        "project": policy.project_name,
        "trusted_publisher_configured": policy.trusted_publisher_configured,
        "workflow_name": policy.workflow_name,
        "release_owner": policy.release_owner,
        "reviewer_count": policy.reviewer_count,
        "issues": issues,
        "warnings": warnings,
        "credential_material_in_report": False,
        "ready_for_release_owner_review": not issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local credential-policy report.")
    parser.add_argument("--output", default="generated/month10-credential-policy/report.json")
    args = parser.parse_args()

    report = review_policy(POLICY)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["ready_for_release_owner_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())