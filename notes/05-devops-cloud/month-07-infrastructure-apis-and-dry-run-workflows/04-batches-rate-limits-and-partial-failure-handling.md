# 04 - Batches, Rate Limits, And Partial Failure Handling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain batching and rate limits in everyday language.
- Split update work into bounded batches.
- Record partial failures without stopping all evidence.
- Design retry-aware code without hiding broken resources.

## 🧠 Layman Explanation

Batching is like carrying groceries in several bags instead of trying to carry the whole store at once. Rate limits are the store manager saying, "You can only use the checkout this many times per minute."

Infrastructure APIs often limit how many requests you can make. Even when they do not, your scripts should avoid sudden bursts. A careful tool updates a small group, records what happened, and moves to the next group.

> Mental model: partial success is still a real result; hiding it is the dangerous part.

## 🌍 Why This Matters

Real providers may throttle API calls, return temporary errors, or fail one resource while others succeed. A beginner script that says only "done" is not enough for operations work. Operators need to know which resources changed, which failed, and whether another run is safe.

| Situation | Bad Habit | Better Habit |
|---|---|---|
| Many resources | Update all in one loop with no limit | Use bounded batches |
| Temporary failure | Crash without evidence | Record failure and continue safely |
| Rate pressure | Retry instantly forever | Cap retries and pause |
| Mixed results | Print "complete" | Report updated, skipped, failed |
| Rerun needed | Duplicate all writes | Keep idempotent plan behavior |

## 📚 Concept Walkthrough

This lesson does not teach advanced distributed-systems retry theory. It teaches a practical beginner pattern:

1. Split update items into batches.
2. Process each item and capture a result.
3. Retry only when the failure is marked temporary.
4. Stop retrying after a small limit.
5. Keep enough evidence to rerun or investigate.

The Cybersecurity Agent lens matters here because rushed retry logic can leak identifiers into logs. The Performance and Concurrency Agent lens matters because unbounded loops and parallel calls can hurt the API you are trying to automate.

## 💻 Code Example

This example processes update work in batches and records partial failures.

```python
from dataclasses import dataclass
import time
import unittest


@dataclass(frozen=True)
class UpdateWorkItem:
    resource_id: str
    tags: dict[str, str]


@dataclass(frozen=True)
class UpdateResult:
    resource_id: str
    status: str
    attempts: int
    message: str


class TemporaryProviderError(Exception):
    pass


class PermanentProviderError(Exception):
    pass


class FakeBatchClient:
    def __init__(self, temporary_failures: dict[str, int], permanent_failures: set[str]) -> None:
        self.temporary_failures = temporary_failures
        self.permanent_failures = permanent_failures
        self.calls: dict[str, int] = {}

    def update_tags(self, resource_id: str, tags: dict[str, str]) -> None:
        self.calls[resource_id] = self.calls.get(resource_id, 0) + 1
        if resource_id in self.permanent_failures:
            raise PermanentProviderError("resource rejected update")
        remaining = self.temporary_failures.get(resource_id, 0)
        if remaining:
            self.temporary_failures[resource_id] = remaining - 1
            raise TemporaryProviderError("temporary provider throttling")


def chunked(items: list[UpdateWorkItem], batch_size: int) -> list[list[UpdateWorkItem]]:
    if batch_size < 1 or batch_size > 20:
        raise ValueError("batch_size must be between 1 and 20")
    return [items[index:index + batch_size] for index in range(0, len(items), batch_size)]


def process_updates(client: FakeBatchClient, items: list[UpdateWorkItem], batch_size: int, max_retries: int) -> list[UpdateResult]:
    if max_retries < 0 or max_retries > 3:
        raise ValueError("max_retries must be between 0 and 3")
    results: list[UpdateResult] = []
    for batch in chunked(items, batch_size):
        for item in batch:
            attempts = 0
            while True:
                attempts += 1
                try:
                    client.update_tags(item.resource_id, item.tags)
                except TemporaryProviderError as error:
                    if attempts > max_retries + 1:
                        results.append(UpdateResult(item.resource_id, "failed-temporary", attempts, str(error)))
                        break
                    time.sleep(0)
                except PermanentProviderError as error:
                    results.append(UpdateResult(item.resource_id, "failed-permanent", attempts, str(error)))
                    break
                else:
                    results.append(UpdateResult(item.resource_id, "updated", attempts, "tag update accepted"))
                    break
    return results


class BatchProcessingTests(unittest.TestCase):
    def test_batches_and_retries_temporary_failures(self) -> None:
        client = FakeBatchClient(temporary_failures={"vm-2": 1}, permanent_failures=set())
        items = [
            UpdateWorkItem("vm-1", {"owner": "platform"}),
            UpdateWorkItem("vm-2", {"owner": "platform"}),
            UpdateWorkItem("vm-3", {"owner": "platform"}),
        ]
        results = process_updates(client, items, batch_size=2, max_retries=2)
        self.assertEqual([result.status for result in results], ["updated", "updated", "updated"])
        self.assertEqual(client.calls["vm-2"], 2)

    def test_records_permanent_failure_without_hiding_other_results(self) -> None:
        client = FakeBatchClient(temporary_failures={}, permanent_failures={"vm-2"})
        items = [UpdateWorkItem("vm-1", {}), UpdateWorkItem("vm-2", {}), UpdateWorkItem("vm-3", {})]
        results = process_updates(client, items, batch_size=2, max_retries=0)
        self.assertEqual([result.status for result in results], ["updated", "failed-permanent", "updated"])


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Retrying forever after throttling.
- Treating permanent provider errors like temporary network errors.
- Stopping the whole run without writing partial evidence.
- Parallelizing mutation calls before the sequential workflow is correct.
- Printing full provider error payloads that may include private identifiers.

## 💡 Reminder

Bounded batching is a reliability feature, not just a performance feature.

## 🧼 Clean-Code Lens

- Validate batch size and retry limits.
- Use specific exception classes for teaching.
- Return one result per work item.
- Keep sleep/backoff behavior isolated and test-friendly.
- Avoid concurrent mutation until ordering and evidence are reliable.

## 🧪 Practice Tasks

1. Add a summary function that counts each result status.
2. Change `time.sleep(0)` to a parameterized delay function for easier testing.
3. Add a test for an invalid `batch_size`.
4. Explain why permanent failures should not be retried blindly.

## ✅ Knowledge Check

1. What problem does batching solve?
2. Why should retry loops have a maximum?
3. What is the difference between a temporary and permanent provider error?
4. Why does the code keep processing after one permanent failure?
5. Why is concurrency not the first optimization to reach for here?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: provider limits, controlled pressure, readable evidence
  WATCH: max_retries, no infinite loop, temporary versus permanent
  CONSIDER: partial failure, one result per item
  WATCH: correctness and evidence before parallel mutation
END
```

## 🔗 Resources

- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Boto3 retries guide](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/retries.html)

## 🧭 Takeaways

- Infrastructure mutation tools should limit request pressure.
- Partial failures need explicit evidence.
- Retry behavior should be bounded, intentional, and easy to test.
