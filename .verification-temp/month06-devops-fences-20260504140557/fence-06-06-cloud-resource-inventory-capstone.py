from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class CloudConfig:
    account_alias: str
    account_id: str
    region: str
    service: str
    permission_mode: str
    max_pages: int = 3


@dataclass(frozen=True)
class Page:
    resources: tuple[dict[str, object], ...]
    next_token: str | None


@dataclass(frozen=True)
class InventoryRecord:
    resource_id: str
    service: str
    region: str
    state: str
    owner: str


class FakeCloudInventoryClient:
    def __init__(self, pages: dict[str | None, Page]) -> None:
        self.pages = pages
        self.calls = 0

    def list_resources(self, token: str | None = None) -> Page:
        self.calls += 1
        return self.pages[token]


def reset_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def mask_identifier(value: str) -> str:
    return "***" if len(value) < 4 else f"***{value[-4:]}"


def validate_config(config: CloudConfig) -> list[str]:
    issues: list[str] = []
    if config.permission_mode != "read-only":
        issues.append("permission mode must be read-only")
    if config.service not in {"compute", "storage", "database"}:
        issues.append("unsupported service")
    if config.max_pages < 1 or config.max_pages > 20:
        issues.append("max_pages must be between 1 and 20")
    if not config.account_id.isdigit():
        issues.append("account id must be numeric before masking")
    return issues


def collect_pages(client: FakeCloudInventoryClient, max_pages: int) -> tuple[list[dict[str, object]], bool, int]:
    token: str | None = None
    resources: list[dict[str, object]] = []
    for page_count in range(1, max_pages + 1):
        page = client.list_resources(token)
        resources.extend(page.resources)
        token = page.next_token
        if token is None:
            return resources, True, page_count
    return resources, False, max_pages


def normalize(raw: dict[str, object], config: CloudConfig) -> InventoryRecord:
    tags = raw.get("tags")
    tag_map = tags if isinstance(tags, dict) else {}
    return InventoryRecord(
        resource_id=str(raw.get("id", "unknown")),
        service=config.service,
        region=config.region,
        state=str(raw.get("state", "unknown")),
        owner=str(tag_map.get("owner", "unknown")),
    )


def write_inventory_report(output_dir: Path, config: CloudConfig, client: FakeCloudInventoryClient) -> dict[str, object]:
    issues = validate_config(config)
    if issues:
        raise ValueError("; ".join(issues))

    raw_resources, complete, page_count = collect_pages(client, config.max_pages)
    records = sorted((normalize(item, config) for item in raw_resources), key=lambda item: item.resource_id)
    payload: dict[str, object] = {
        "metadata": {
            "account_alias": config.account_alias,
            "account_id": mask_identifier(config.account_id),
            "region": config.region,
            "service": config.service,
            "page_count": page_count,
            "resource_count": len(records),
            "scan_complete": complete,
        },
        "resources": [asdict(record) for record in records],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "inventory.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "summary.txt").write_text(
        f"{config.account_alias} {config.service} inventory: {len(records)} resources; complete={complete}\n",
        encoding="utf-8",
    )
    return payload


class CloudInventoryCapstoneTests(unittest.TestCase):
    def test_writes_redacted_complete_inventory(self) -> None:
        root = Path(".verification-temp") / "cloud-inventory-capstone"
        reset_output(root)
        config = CloudConfig("dev-platform", "123456789012", "us-east-1", "compute", "read-only")
        client = FakeCloudInventoryClient({
            None: Page(({"id": "vm-2", "state": "stopped", "tags": {"owner": "ops"}},), "next"),
            "next": Page(({"id": "vm-1", "state": "running", "tags": {}},), None),
        })
        payload = write_inventory_report(root, config, client)
        saved = json.loads((root / "inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, payload)
        self.assertEqual(saved["metadata"]["account_id"], "***9012")
        self.assertTrue(saved["metadata"]["scan_complete"])
        self.assertEqual(saved["resources"][0]["resource_id"], "vm-1")

    def test_page_limit_marks_report_incomplete(self) -> None:
        root = Path(".verification-temp") / "cloud-inventory-limited"
        reset_output(root)
        config = CloudConfig("dev-platform", "123456789012", "us-east-1", "storage", "read-only", max_pages=1)
        client = FakeCloudInventoryClient({
            None: Page(({"id": "bucket-1", "state": "active"},), "more"),
            "more": Page(({"id": "bucket-2", "state": "active"},), None),
        })
        payload = write_inventory_report(root, config, client)
        self.assertFalse(payload["metadata"]["scan_complete"])
        self.assertEqual(payload["metadata"]["resource_count"], 1)

    def test_rejects_broad_permission_mode(self) -> None:
        root = Path(".verification-temp") / "cloud-inventory-rejected"
        reset_output(root)
        config = CloudConfig("prod", "123456789012", "us-east-1", "compute", "admin")
        client = FakeCloudInventoryClient({None: Page((), None)})
        with self.assertRaises(ValueError):
            write_inventory_report(root, config, client)


if __name__ == "__main__":
    unittest.main()
