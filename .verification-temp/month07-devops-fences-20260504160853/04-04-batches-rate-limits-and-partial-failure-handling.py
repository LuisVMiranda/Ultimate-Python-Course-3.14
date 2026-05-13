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
