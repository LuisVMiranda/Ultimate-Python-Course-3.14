# 04 - Resource Inventory Report Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Normalize cloud resources into stable inventory records.
- Explain why report contracts matter to teams.
- Avoid leaking raw provider payloads.
- Write JSON inventory output that is predictable and testable.

## 🧠 Layman Explanation

A cloud provider response is like a box of receipts from different stores. Each receipt has useful details, but the layout is different. A report contract is the spreadsheet format you choose so every teammate can read the same columns.

For inventory work, the report contract should keep what matters and leave out details that are noisy, private, or provider-specific.

> Mental model: raw cloud data is provider-shaped; inventory reports should be team-shaped.

## 🌍 Why This Matters

Inventory reports support audits, cleanup projects, cost reviews, incident response, and migration planning. If every script emits a different shape, downstream tools and teammates cannot trust the output.

| Field | Why It Helps | Safety Concern |
|---|---|---|
| `resource_id` | Tracks the object | May reveal naming conventions |
| `service` | Groups resources | Should be normalized |
| `region` | Shows location | Must match scan scope |
| `state` | Shows running or inactive status | Missing states need defaults |
| `tags` | Helps ownership review | Tags can contain private text |
| `scan_complete` | Explains confidence | Must be honest |

## 📚 Concept Walkthrough

A good beginner report contract should:

- use a small set of stable keys;
- avoid dumping raw provider responses;
- sort records for readable diffs;
- mask sensitive-looking identifiers when shown in summaries;
- include metadata such as region, service, page count, and completion status.

The JSON file can contain enough detail for team review, while terminal output should stay shorter and more heavily redacted.

## 💻 Code Example

This example normalizes raw resource dictionaries into a predictable report.

```python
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
```

## ⚠️ Common Mistakes

- Saving raw SDK responses as the public report contract.
- Forgetting to state whether the scan completed.
- Letting missing fields crash the entire inventory.
- Sorting by provider response order instead of a stable key.

## 💡 Reminder

Inventory output is part of the product. Treat its fields as a contract, not a casual printout.

## 🧼 Clean-Code Lens

- Normalize raw data at one boundary.
- Use defaults for missing optional fields.
- Keep metadata separate from resource records.
- Sort output for stable code reviews.
- Test the JSON shape, not just the happy-path string.

## 🧪 Practice Tasks

1. Add a `cost_center` field with a default of `unknown`.
2. Add a metadata field for `page_count`.
3. Create a short terminal summary that hides resource IDs.
4. Explain why raw provider payloads are risky as long-term reports.

## ✅ Knowledge Check

1. What is a report contract?
2. Why should raw SDK responses be normalized?
3. Why does the report include `scan_complete`?
4. How does sorting help code reviews and audits?
5. What default does the example use for missing owner tags?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: stable keys, metadata, resources
  WATCH: raw provider data can be noisy and private
  CONSIDER: scan_complete, sorted records, default owner
  WATCH: contract should support teammates and downstream tools
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [AWS resource tagging user guide](https://docs.aws.amazon.com/tag-editor/latest/userguide/tagging.html)
- [Azure resource tagging documentation](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/tag-resources)
- [Google Cloud labels documentation](https://cloud.google.com/resource-manager/docs/creating-managing-labels)

## 🧭 Takeaways

- Inventory reports should be stable, small, and reviewable.
- Metadata tells readers how much confidence to place in the report.
- Normalization keeps provider-specific responses from becoming team debt.
