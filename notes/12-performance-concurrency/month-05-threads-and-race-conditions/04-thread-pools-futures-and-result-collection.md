# Thread Pools, Futures, and Result Collection

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a thread pool is often cleaner than manual threads.
- Submit several independent jobs to `ThreadPoolExecutor`.
- Collect results with futures.
- Handle worker errors without losing the whole batch.
- Preserve input-to-result traceability.

## 🧠 Layman Explanation

A thread pool is like a small team that waits for assigned tasks. Instead of hiring a new person for every tiny job, you decide the team size and hand them a queue of work. A future is the claim ticket for one task: it will eventually hold the result or the error.

> Key mental model: a future is not the result yet; it is a handle you use to ask what happened later.

Thread pools are helpful when you have many similar blocking tasks. They keep worker count bounded and give you a standard way to collect results.

## 🌍 Why This Matters

Real production tools often need to process a batch: check many internal URLs, read many files, validate many records, or download many assets. If one item fails, the tool should report that item clearly and continue processing the rest when safe.

Thread pools also reduce lifecycle mistakes. The `with ThreadPoolExecutor(...)` block shuts down the pool when the block exits, making cleanup visible.

## 📚 Concept Walkthrough

| Idea | Plain meaning | Practical use |
|---|---|---|
| Executor | Object that owns worker threads | Bounded pool for many jobs |
| Future | Handle for a scheduled job | Collect result or error later |
| Submit | Schedule one callable | Keep input-to-future mapping |
| Result | Return value or raised error | Report success and failure clearly |
| Completion order | Jobs finish when they finish | Use `as_completed()` for responsive reporting |

## 💻 Code Example

This example uses a fake transport, so it never touches the network. Each future is mapped back to the original URL.

```python
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep
from urllib.parse import urlparse


class FakeTransport:
    def __init__(self, payloads: dict[str, str]) -> None:
        self._payloads = payloads

    def fetch_text(self, url: str) -> str:
        sleep(0.02)
        if url not in self._payloads:
            raise LookupError(f"No fake payload for {url}")
        return self._payloads[url]


def validate_https_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Only fictional HTTPS URLs are accepted: {url}")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not appear in URLs.")
    return url


def fetch_preview(url: str, transport: FakeTransport) -> str:
    clean_url = validate_https_url(url)
    text = transport.fetch_text(clean_url)
    return text[:40]


def fetch_many(urls: list[str], transport: FakeTransport) -> dict[str, str]:
    results: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="preview") as pool:
        future_to_url = {
            pool.submit(fetch_preview, url, transport): url
            for url in urls
        }

        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                results[url] = f"ok: {future.result()}"
            except (LookupError, ValueError) as error:
                results[url] = f"error: {error}"

    return results


def main() -> None:
    payloads = {
        "https://docs.local/intro.txt": "Welcome to the internal guide.",
        "https://docs.local/setup.txt": "Install from the approved package source.",
    }
    urls = [
        "https://docs.local/intro.txt",
        "https://docs.local/missing.txt",
        "file:///private/report.txt",
        "https://docs.local/setup.txt",
    ]

    for url, status in fetch_many(urls, FakeTransport(payloads)).items():
        print(f"{url} -> {status}")


if __name__ == "__main__":
    main()
```

The pool does not hide errors. It gives your code a structured place to decide what each error means for the batch.

## ⚠️ Common Mistakes

- Losing the link between a future and the input that created it.
- Calling `future.result()` without deciding how to handle worker exceptions.
- Using too many workers and overwhelming files, services, or the local machine.
- Passing real secrets or private paths into logs.
- Treating completion order as the same as input order.

## 💡 Reminder

When collecting threaded results, always know which input each result belongs to.

## 🧼 Clean-Code Lens

- Validate inputs before slow work.
- Keep the worker function focused on one item.
- Use bounded worker counts.
- Convert exceptions into clear per-item statuses at the batch boundary.
- Do not log credentials, private local paths, or full sensitive payloads.

## 🧪 Practice Tasks

1. Add another fake payload and URL to the input list.
2. Change `max_workers` to `1` and compare completion behavior.
3. Add a URL containing credentials and explain why validation rejects it.
4. Change the result value to include payload length instead of preview text.

## ✅ Knowledge Check

1. What does a future represent?
2. Why does the example keep a `future_to_url` dictionary?
3. What happens when a worker raises `LookupError`?
4. Why is fake transport safer than live networking in a beginner lesson?
5. Why can completion order differ from input order?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: scheduled job, later result, possible error
END

CHECK 2
BEGIN
  CONSIDER: traceability, reporting, input identity
END

CHECK 3
BEGIN
  CONSIDER: future result, caught error, per-item status
END

CHECK 4
BEGIN
  CONSIDER: deterministic data, no probing, privacy boundary
END

CHECK 5
BEGIN
  CONSIDER: variable duration, worker scheduling, as-completed behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Official Python 3.14 documentation: `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Thread pools bound worker count and simplify cleanup.
- Futures carry either successful results or worker errors.
- Result collection must preserve traceability and privacy.

