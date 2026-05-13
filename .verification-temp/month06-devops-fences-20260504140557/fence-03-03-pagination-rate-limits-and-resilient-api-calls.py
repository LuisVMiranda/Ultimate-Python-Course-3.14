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
