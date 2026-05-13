from dataclasses import dataclass
import unittest


class CloudAccessError(RuntimeError):
    pass


@dataclass(frozen=True)
class Resource:
    resource_id: str
    state: str


class FakeComputeClient:
    def __init__(self, resources: list[Resource], allowed: bool = True) -> None:
        self.resources = resources
        self.allowed = allowed
        self.calls = 0

    def list_compute_resources(self) -> list[Resource]:
        self.calls += 1
        if not self.allowed:
            raise CloudAccessError("read permission missing")
        return list(self.resources)


def inventory_compute(client: FakeComputeClient) -> dict[str, object]:
    try:
        resources = client.list_compute_resources()
    except CloudAccessError as exc:
        return {"ok": False, "error": str(exc), "resources": []}

    running = [resource for resource in resources if resource.state == "running"]
    return {
        "ok": True,
        "error": None,
        "resources": [resource.resource_id for resource in running],
    }


class CloudAutomationTests(unittest.TestCase):
    def test_inventory_filters_running_resources(self) -> None:
        client = FakeComputeClient([
            Resource("vm-1", "running"),
            Resource("vm-2", "stopped"),
        ])
        report = inventory_compute(client)
        self.assertTrue(report["ok"])
        self.assertEqual(report["resources"], ["vm-1"])
        self.assertEqual(client.calls, 1)

    def test_permission_error_becomes_reported_failure(self) -> None:
        client = FakeComputeClient([], allowed=False)
        report = inventory_compute(client)
        self.assertFalse(report["ok"])
        self.assertEqual(report["resources"], [])
        self.assertIn("permission", str(report["error"]))


if __name__ == "__main__":
    unittest.main()
