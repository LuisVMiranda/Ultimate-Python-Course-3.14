from dataclasses import dataclass, asdict
import json
import unittest


@dataclass(frozen=True)
class InventoryRecord:
    resource_id: str
    service: str
    region: str
    state: str
    owner: str


def normalize_resource(raw: dict[str, object], service: str, region: str) -> InventoryRecord:
    tags = raw.get("tags")
    tag_map = tags if isinstance(tags, dict) else {}
    owner = str(tag_map.get("owner", "unknown"))
    return InventoryRecord(
        resource_id=str(raw.get("id", "unknown")),
        service=service,
        region=region,
        state=str(raw.get("state", "unknown")),
        owner=owner,
    )


def build_inventory_report(
    raw_resources: list[dict[str, object]],
    service: str,
    region: str,
    scan_complete: bool,
) -> str:
    records = [normalize_resource(item, service, region) for item in raw_resources]
    records.sort(key=lambda record: record.resource_id)
    payload = {
        "metadata": {
            "service": service,
            "region": region,
            "resource_count": len(records),
            "scan_complete": scan_complete,
        },
        "resources": [asdict(record) for record in records],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


class InventoryReportTests(unittest.TestCase):
    def test_report_has_stable_shape(self) -> None:
        report_text = build_inventory_report(
            [
                {"id": "vm-2", "state": "stopped", "tags": {"owner": "ops"}},
                {"id": "vm-1", "state": "running", "tags": {}},
            ],
            service="compute",
            region="us-east-1",
            scan_complete=True,
        )
        payload = json.loads(report_text)
        self.assertEqual(payload["metadata"]["resource_count"], 2)
        self.assertEqual(payload["resources"][0]["resource_id"], "vm-1")
        self.assertEqual(payload["resources"][0]["owner"], "unknown")

    def test_missing_fields_get_defaults(self) -> None:
        report_text = build_inventory_report([{}], "storage", "us-east-1", False)
        payload = json.loads(report_text)
        self.assertFalse(payload["metadata"]["scan_complete"])
        self.assertEqual(payload["resources"][0]["state"], "unknown")


if __name__ == "__main__":
    unittest.main()
