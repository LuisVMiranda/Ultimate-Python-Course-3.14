# 03 - Pagination, Rate Limits, And Resilient API Calls

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why cloud inventory often arrives in pages.
- Collect paginated results with explicit safety limits.
- Distinguish transient API problems from permanent configuration problems.
- Build retry-aware logic around a fake cloud client.

## 🧠 Layman Explanation

A cloud provider does not usually hand you every resource in one giant response. It gives you a page of results and a marker that says, "ask again from here." This is like receiving a long customer list one sheet at a time.

Rate limits are the provider's way of saying, "slow down." A good script respects that signal instead of hammering the API or hiding the problem.

> Mental model: pagination controls how much you receive; rate limits control how fast you ask.

## 🌍 Why This Matters

Inventory scripts run during audits, incidents, migrations, and cost reviews. They must finish reliably without flooding cloud APIs or silently skipping resources. A professional script makes its limits visible.

| Concern | Risk | Safer Habit |
|---|---|---|
| Pagination | Missing later pages | Loop until no token remains |
| Page limit | Infinite or expensive scans | Set `max_pages` |
| Rate limit | Temporary provider refusal | Retry a bounded number of times |
| Missing permission | Permanent failure | Stop and report clearly |
| Partial report | Misleading evidence | Include completion status |

## 📚 Concept Walkthrough

Cloud SDKs expose pagination differently. Some SDKs provide paginator helpers; others return a continuation token. The durable pattern is the same:

1. Ask for the first page.
2. Add resources from the page.
3. Check for a next token.
4. Stop when no token remains or a configured limit is reached.
5. Report whether the inventory is complete.

## 💻 Code Example

This example uses a fake client with token-based pages and a bounded collector.

```python
from dataclasses import dataclass
import unittest


class RateLimitedError(RuntimeError):
    pass


@dataclass(frozen=True)
class InventoryPage:
    resources: tuple[str, ...]
    next_token: str | None


class FakeCloudClient:
    def __init__(self, pages: dict[str | None, InventoryPage], fail_once: bool = False) -> None:
        self.pages = pages
        self.fail_once = fail_once
        self.calls = 0

    def list_resources(self, token: str | None = None) -> InventoryPage:
        self.calls += 1
        if self.fail_once:
            self.fail_once = False
            raise RateLimitedError("temporary rate limit")
        return self.pages[token]


def fetch_page_with_retry(client: FakeCloudClient, token: str | None, retries: int) -> InventoryPage:
    attempts = 0
    while True:
        try:
            return client.list_resources(token)
        except RateLimitedError:
            attempts += 1
            if attempts > retries:
                raise


def collect_inventory(client: FakeCloudClient, max_pages: int, retries: int = 1) -> tuple[list[str], bool]:
    resources: list[str] = []
    token: str | None = None
    complete = False
    for _ in range(max_pages):
        page = fetch_page_with_retry(client, token, retries)
        resources.extend(page.resources)
        token = page.next_token
        if token is None:
            complete = True
            break
    return resources, complete


class PaginationTests(unittest.TestCase):
    def test_collects_all_pages(self) -> None:
        client = FakeCloudClient({
            None: InventoryPage(("vm-1",), "page-2"),
            "page-2": InventoryPage(("vm-2",), None),
        })
        resources, complete = collect_inventory(client, max_pages=3)
        self.assertEqual(resources, ["vm-1", "vm-2"])
        self.assertTrue(complete)

    def test_page_limit_marks_incomplete(self) -> None:
        client = FakeCloudClient({
            None: InventoryPage(("vm-1",), "page-2"),
            "page-2": InventoryPage(("vm-2",), None),
        })
        resources, complete = collect_inventory(client, max_pages=1)
        self.assertEqual(resources, ["vm-1"])
        self.assertFalse(complete)

    def test_transient_rate_limit_can_recover(self) -> None:
        client = FakeCloudClient({None: InventoryPage(("bucket-1",), None)}, fail_once=True)
        resources, complete = collect_inventory(client, max_pages=2, retries=1)
        self.assertEqual(resources, ["bucket-1"])
        self.assertTrue(complete)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Writing `while True` without a page limit or clear break condition.
- Treating every SDK error as retryable.
- Producing a report that does not say whether the scan completed.
- Sleeping blindly instead of using provider retry guidance in real projects.

## 💡 Reminder

An incomplete inventory can still be useful, but only if the report says it is incomplete.

## 🧼 Clean-Code Lens

- Keep retry behavior small and testable.
- Return completion status with collected data.
- Avoid hiding pagination tokens in global variables.
- Bound pages and retries from configuration.
- Separate provider-specific client code from collection logic.

## 🧪 Practice Tasks

1. Add a `max_resources` limit to `collect_inventory`.
2. Add a permanent `PermissionDeniedError` that should not retry.
3. Record the number of pages collected in the return value.
4. Explain why a rate limit is not the same as a bug in your code.

## ✅ Knowledge Check

1. Why do cloud APIs often return paginated responses?
2. What does `max_pages` protect against?
3. Why should permanent permission errors stop quickly?
4. How does the example mark an incomplete inventory?
5. Why are fake clients enough for this lesson?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: large result sets, continuation tokens
  WATCH: bounded pages, bounded retries, completion flag
  CONSIDER: transient rate limit versus permanent permission failure
  WATCH: fake client tests collector behavior without live API access
END
```

## 🔗 Resources

- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Boto3 paginators documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html)
- [Azure SDK pagination guidance](https://learn.microsoft.com/en-us/azure/developer/python/sdk/fundamentals/common-types-response)
- [Google Cloud retry configuration guide](https://cloud.google.com/storage/docs/retry-strategy)

## 🧭 Takeaways

- Pagination is normal cloud API behavior.
- Bounded loops protect reliability, cost, and provider limits.
- Reports should make partial inventory status visible.
