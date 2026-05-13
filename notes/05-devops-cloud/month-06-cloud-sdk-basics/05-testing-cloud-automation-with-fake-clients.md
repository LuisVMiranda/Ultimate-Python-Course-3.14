# 05 - Testing Cloud Automation With Fake Clients

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why cloud automation should be tested without live accounts first.
- Build a fake client that behaves like a small SDK boundary.
- Test successful, paginated, and failed inventory behavior.
- Keep provider calls outside pure report logic.

## 🧠 Layman Explanation

Testing a cloud script against a real account is like practicing driving in traffic before checking whether the brakes work. You should first prove the steering, brakes, and dashboard in a controlled place.

A fake client is that controlled place. It behaves enough like the real SDK boundary to test your code, but it never reaches the internet or touches production.

> Mental model: fake clients test your decisions before real clients test your assumptions.

## 🌍 Why This Matters

Cloud tests that require real credentials are slower, riskier, and harder for teammates to run. Live integration tests can be useful later, but beginner DevOps automation should first pass fast local tests.

| Test Type | Purpose | Beginner Default |
|---|---|---|
| Pure unit test | Validate data logic | Use often |
| Fake-client test | Validate SDK boundary behavior | Use for this month |
| Contract test | Validate report shape | Use before handoff |
| Live integration test | Validate real provider assumptions | Add only with approval |
| Destructive test | Validate changes to infrastructure | Avoid in beginner material |

## 📚 Concept Walkthrough

The safest design is to keep these layers separate:

- configuration validation;
- cloud client calls;
- pagination collection;
- normalization;
- reporting;
- output writing.

When these layers are separate, tests can cover most behavior without real credentials. Later, a small approved integration test can verify provider-specific details.

## 💻 Code Example

This example tests an inventory function with a fake client and an explicit failure.

```python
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
```

## ⚠️ Common Mistakes

- Calling real cloud APIs inside ordinary unit tests.
- Mocking so much that the test no longer resembles the SDK boundary.
- Treating permission failures as empty inventory.
- Testing only success and skipping error evidence.

## 💡 Reminder

An empty inventory and a failed inventory are different results. Your tests should protect that difference.

## 🧼 Clean-Code Lens

- Put fake clients behind the same method names your logic expects.
- Keep failure output explicit.
- Count client calls when unnecessary duplicate calls matter.
- Test filtering and error handling separately.
- Save live-provider tests for a controlled later stage.

## 🧪 Practice Tasks

1. Add a `database` fake client with the same testing pattern.
2. Add a test for an unknown resource state.
3. Change the report so it includes `resource_count`.
4. Explain which layer would change when moving from a fake client to a real SDK.

## ✅ Knowledge Check

1. Why are fake clients useful for cloud automation tests?
2. Why is a permission error not the same as an empty result?
3. What does `client.calls` help verify?
4. Which layer should contain provider-specific SDK calls?
5. When might a live integration test be justified?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: local, fast, no credentials, no production effects
  WATCH: failed access should report failure, not empty success
  CONSIDER: call count, SDK boundary layer, approved integration stage
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Boto3 error handling guide](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/error-handling.html)
- [Azure SDK testing guidance](https://learn.microsoft.com/en-us/azure/developer/python/sdk/fundamentals/testing)

## 🧭 Takeaways

- Test cloud logic locally before using live accounts.
- Fake clients make SDK boundaries visible and safe.
- Failure reports should preserve the difference between no data and no access.
