# 01 - Cloud Accounts, Regions, APIs, And SDK Clients

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cloud SDK clients in everyday language.
- Distinguish accounts, regions, resources, APIs, and SDKs.
- Identify why cloud automation needs safety boundaries.
- Model a cloud inventory request with readable Python.

## 🧠 Layman Explanation

A cloud SDK is like a professional remote control for a cloud provider. The cloud provider owns the machines, databases, networks, and storage. Your Python program presses carefully named buttons on the remote control, and the provider performs the action if your credentials are allowed to do it.

An SDK client is one configured remote control. It usually points at one service, one region, and one credential context. If the client is configured too broadly or used carelessly, a small script can inspect or change more than the developer intended.

> Mental model: cloud SDK code is local Python, but the effects and data live somewhere else.

## 🌍 Why This Matters

DevOps teams use Python to answer operational questions such as "which compute instances are running?", "which storage buckets are public?", or "which resources are missing tags?" These scripts help teams move faster, but they also handle sensitive infrastructure information.

| Term | Plain Meaning | Professional Concern |
|---|---|---|
| Account | A billing and permission boundary | Do not scan the wrong environment |
| Region | A geographic cloud location | Resources may differ by region |
| API | Provider contract for actions | Calls can fail, throttle, or return pages |
| SDK | Python library around APIs | Still needs timeouts, retries, and review |
| Resource | Cloud object such as a VM or bucket | Often contains names, owners, or data hints |

## 📚 Concept Walkthrough

Most cloud SDK work follows the same path:

1. Decide the account and region.
2. Create a client for a service.
3. Call a read-only API method.
4. Handle pages, errors, and missing fields.
5. Normalize the result into a report.
6. Avoid printing credentials, full account IDs, or private naming conventions.

This month uses fake clients so you can learn the shape of the work without needing AWS, Azure, Google Cloud, or any secret keys.

## 💻 Code Example

This example models an inventory request. It does not contact a cloud provider.

```python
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
```

## ⚠️ Common Mistakes

- Treating an SDK as harmless because the code runs on your laptop.
- Mixing account, region, service, and output formatting in one function.
- Printing full resource names or account identifiers into public logs.
- Assuming every cloud provider uses the same pagination or error format.

## 💡 Reminder

Start cloud automation with read-only inventory work before writing scripts that modify infrastructure.

## 🧼 Clean-Code Lens

- Represent requests with structured data.
- Validate scope before making calls.
- Keep cloud calls separate from report formatting.
- Use fake clients in beginner tests.
- Prefer clear names over provider-specific abbreviations in teaching code.

## 🧪 Practice Tasks

1. Add a `network` service to the allowed service list.
2. Add a validation rule that rejects empty account aliases.
3. Write a sentence explaining why `include_stopped=True` changes inventory scope.
4. Create two requests for different regions and compare their descriptions.

## ✅ Knowledge Check

1. What is the difference between a cloud API and a cloud SDK?
2. Why does a region matter when collecting inventory?
3. Why should inventory scripts validate scope before calling a provider?
4. What makes fake clients useful for beginner cloud automation?
5. Which part of the example separates data from behavior?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: provider contract, Python wrapper, configured client
  CONSIDER: account, region, service, read-only scope
  WATCH: fake client avoids real credentials and production calls
  WATCH: dataclass request separates fields from validation
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Boto3 quickstart](https://docs.aws.amazon.com/boto3/latest/guide/quickstart.html)
- [Azure SDK for Python overview](https://learn.microsoft.com/en-us/azure/developer/python/sdk/azure-sdk-overview)
- [Google Cloud Python client libraries](https://docs.cloud.google.com/python/docs/reference)

## 🧭 Takeaways

- SDK clients are configured gateways to provider APIs.
- Cloud scripts need explicit account, region, service, and permission boundaries.
- Read-only fake-client examples teach the workflow without risking live resources.
