from dataclasses import dataclass
import unittest


ALLOWED_SERVICES = {"compute", "storage", "database"}
PROTECTED_TAGS = {"billing_code", "security_owner"}


@dataclass(frozen=True)
class TagChangeRequest:
    account_alias: str
    region: str
    service: str
    resource_ids: tuple[str, ...]
    desired_tags: dict[str, str]
    mode: str = "dry-run"


def validate_tag_change_request(request: TagChangeRequest) -> list[str]:
    issues: list[str] = []
    if request.mode not in {"dry-run", "apply"}:
        issues.append("mode must be dry-run or apply")
    if request.service not in ALLOWED_SERVICES:
        issues.append("service is not supported")
    if not request.account_alias or " " in request.account_alias:
        issues.append("account alias must be compact")
    if not request.region or " " in request.region:
        issues.append("region must be compact")
    if not request.resource_ids:
        issues.append("at least one resource id is required")
    if len(request.resource_ids) > 10:
        issues.append("resource scope is too broad for beginner automation")
    if "*" in request.resource_ids:
        issues.append("wildcard resource ids are not allowed")
    if not request.desired_tags:
        issues.append("at least one desired tag is required")
    protected_changes = sorted(set(request.desired_tags) & PROTECTED_TAGS)
    if protected_changes:
        issues.append(f"protected tags require a separate change process: {', '.join(protected_changes)}")
    return issues


def describe_scope(request: TagChangeRequest) -> str:
    return (
        f"{request.mode} {request.service} tag change in "
        f"{request.account_alias}/{request.region} for {len(request.resource_ids)} resources"
    )


class MutationBoundaryTests(unittest.TestCase):
    def test_narrow_request_is_valid(self) -> None:
        request = TagChangeRequest(
            account_alias="dev-platform",
            region="us-east-1",
            service="compute",
            resource_ids=("vm-101", "vm-102"),
            desired_tags={"owner": "platform"},
        )
        self.assertEqual(validate_tag_change_request(request), [])
        self.assertIn("2 resources", describe_scope(request))

    def test_broad_request_is_rejected(self) -> None:
        request = TagChangeRequest(
            account_alias="prod main",
            region="us east 1",
            service="compute",
            resource_ids=("*",),
            desired_tags={"billing_code": "private"},
            mode="apply-now",
        )
        issues = validate_tag_change_request(request)
        self.assertGreaterEqual(len(issues), 4)


if __name__ == "__main__":
    unittest.main()
