# 06 - Cloud Resource Inventory Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small cloud inventory reporter with fake clients.
- Validate scope, pagination, redaction, and report contracts.
- Write JSON evidence to a workspace-local output folder.
- Test the capstone without real cloud credentials.

## 🧠 Layman Explanation

This capstone is a practice audit. You will ask a fake cloud account what resources exist, collect the answers page by page, normalize them into a report, and prove the output is safe enough for a teammate to review.

The point is not to show off a cloud account. The point is to show that you understand the habits behind cloud automation: scope, least privilege, pagination, clear evidence, and tests.

> Mental model: a credible cloud portfolio project proves control before it proves access.

## 🌍 Why This Matters

Real teams often need quick inventory during audits, migrations, cost cleanup, or incident support. A strong junior DevOps project can demonstrate that you know how to inspect infrastructure without changing it, leaking credentials, or hiding uncertainty.

| Capstone Part | Professional Signal | Safety Rule |
|---|---|---|
| Config validation | Knows scope matters | Reject broad or unclear settings |
| Fake clients | Tests without credentials | No live accounts required |
| Pagination | Handles real API shape | Bound pages |
| JSON report | Produces handoff evidence | Stable contract |
| Redacted summary | Communicates safely | Mask account identifiers |
| Tests | Proves behavior | Cover success and limits |

## 📚 Concept Walkthrough

The capstone has six steps:

1. Build a configuration object.
2. Validate account, region, service, and permission mode.
3. Collect paginated fake resources with a page limit.
4. Normalize resources into report records.
5. Write `inventory.json` and `summary.txt`.
6. Test the generated files and safety behavior.

In a later professional project, only the client adapter should need to change from fake SDK calls to real provider SDK calls.

## 💻 Code Example

This script creates a tested inventory toolkit. It writes only inside `.verification-temp`.

```python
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
```

## ⚠️ Common Mistakes

- Treating a fake-client capstone as less valuable because it does not use real credentials.
- Forgetting to mark incomplete reports when page limits stop the scan.
- Writing full account IDs to summaries.
- Combining client calls, normalization, file writing, and validation into one tangled function.

## 💡 Reminder

A safe cloud capstone should be easy for another developer to run without asking for secrets.

## 🧼 Clean-Code Lens

- Keep the client adapter small.
- Validate configuration before collecting resources.
- Return structured payloads from report writers.
- Sort records for stable diffs.
- Keep output in a predictable project-local folder.
- Test both completion and incomplete-scan behavior.

## 🧪 Practice Tasks

1. Add a `network` service and update the validation tests.
2. Add a `generated_at` field to metadata and decide how to test it.
3. Add a terminal summary that groups resources by state.
4. Write a handoff note explaining how a real SDK adapter could replace the fake client.

## ✅ Knowledge Check

1. Why does this capstone avoid real cloud credentials?
2. Which function validates least-privilege scope?
3. How does the report show that pagination stopped early?
4. Why are resource records sorted before writing JSON?
5. What should change when adapting this design to a real provider SDK?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: safe local run, fake clients, no production access
  WATCH: validate_config, permission_mode, max_pages
  CONSIDER: scan_complete false, resource_count, page_count
  WATCH: stable diffs, client adapter only changes for real SDK
END
```

## 🔗 Resources

- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Boto3 quickstart](https://docs.aws.amazon.com/boto3/latest/guide/quickstart.html)
- [Azure SDK for Python overview](https://learn.microsoft.com/en-us/azure/developer/python/sdk/azure-sdk-overview)
- [Google Cloud Python client libraries](https://docs.cloud.google.com/python/docs/reference)

## 🧭 Takeaways

- Cloud inventory tools should prove scope control, pagination, reporting, and tests.
- Fake clients are a professional first step, not a shortcut.
- The safest future migration path changes the client adapter while preserving validation and report contracts.
