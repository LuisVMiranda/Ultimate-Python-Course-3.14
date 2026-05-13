from dataclasses import dataclass
import unittest


VALID_SERVICES = {"compute", "storage", "database"}


@dataclass(frozen=True)
class InventoryRequest:
    account_alias: str
    region: str
    service: str
    include_stopped: bool = False


def validate_inventory_request(request: InventoryRequest) -> list[str]:
    issues: list[str] = []
    if not request.account_alias.replace("-", "").isalnum():
        issues.append("account alias should use simple letters, numbers, or hyphens")
    if not request.region or " " in request.region:
        issues.append("region must be a compact provider region name")
    if request.service not in VALID_SERVICES:
        issues.append(f"service must be one of: {', '.join(sorted(VALID_SERVICES))}")
    return issues


def describe_request(request: InventoryRequest) -> str:
    stopped = "including stopped resources" if request.include_stopped else "running resources only"
    return f"Inventory {request.service} in {request.account_alias}/{request.region}: {stopped}"


class InventoryRequestTests(unittest.TestCase):
    def test_valid_request(self) -> None:
        request = InventoryRequest("dev-platform", "us-east-1", "compute")
        self.assertEqual(validate_inventory_request(request), [])
        self.assertIn("running resources only", describe_request(request))

    def test_invalid_request_is_reported(self) -> None:
        request = InventoryRequest("prod account", "us east 1", "secrets")
        issues = validate_inventory_request(request)
        self.assertEqual(len(issues), 3)


if __name__ == "__main__":
    unittest.main()
