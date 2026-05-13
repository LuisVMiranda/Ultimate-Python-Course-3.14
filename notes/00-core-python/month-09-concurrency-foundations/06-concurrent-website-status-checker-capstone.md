# 06 - Concurrent Website Status Checker Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a bounded concurrent command-line tool.
- Validate URL input before making requests.
- Use `ThreadPoolExecutor` for blocking network-style checks.
- Apply per-request timeouts and structured error reporting.
- Test the design without depending on live websites.
- Review the project for security, reliability, and maintainability.

## 🧠 Layman Explanation

A website status checker is like calling several stores to ask, "Are you open?" If you call one store, wait, then call the next, the work is slow. If several workers call different stores at the same time, the job finishes sooner.

But the workers still need rules: how many calls at once, how long to wait, what counts as a useful answer, and what information must not be printed.

> Mental model: a concurrent checker should be fast because it is organized, not because it is reckless.

## 🌍 Why This Matters

This capstone is realistic job-market practice. Many junior developers write internal tools that check services, URLs, files, queues, or scheduled jobs. A professional version must handle more than the happy path:

- Invalid input.
- Slow responses.
- HTTP error status codes.
- DNS or connection failures.
- Output that automation can parse.
- Tests that do not rely on public websites.
- Logs that avoid leaking credentials.

## 📚 Capstone Requirements

Build `statuschecker`, a small command-line utility.

| Requirement | Detail |
|---|---|
| Input | Text file with one URL per non-empty line |
| Accepted schemes | `http` and `https` only |
| Rejected input | Empty file, unsupported scheme, missing host, credentials in URL |
| Concurrency | Bounded `ThreadPoolExecutor` worker count |
| Timeout | Per-request timeout |
| Output | URL, status code when available, elapsed milliseconds, and error category |
| Exit code `0` | All checks completed and no invalid input |
| Exit code `1` | Checks completed but one or more URLs failed |
| Exit code `2` | Invalid command arguments or invalid input file |
| Tests | URL validation, formatting, CLI decisions, and fake checker behavior |

## 🗂️ Suggested Project Layout

```text
statuschecker/
  README.md
  pyproject.toml
  src/
    statuschecker/
      __init__.py
      cli.py
      core.py
      formatting.py
      url_rules.py
  tests/
    test_cli.py
    test_core.py
    test_formatting.py
    test_url_rules.py
```

The course lesson stays in `notes/`. Your capstone project lives in a separate practice folder.

## 💻 URL Validation Example

Treat URLs as untrusted input. The checker should reject risky shapes before starting worker threads.

```python
from urllib.parse import urlparse


ALLOWED_SCHEMES = {"http", "https"}


def validate_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        raise ValueError("URL must not be empty")

    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES:
        raise ValueError("URL scheme must be http or https")
    if not parsed.netloc:
        raise ValueError("URL must include a host")
    if parsed.username or parsed.password:
        raise ValueError("URL must not include credentials")

    return url
```

This does not make every URL safe. It creates a beginner-friendly baseline: only expected schemes, a host, and no embedded credentials.

## 💻 Blocking Check Function

The standard-library `urllib.request` API is blocking, so a bounded thread pool is a reasonable fit.

```python
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import time


USER_AGENT = "python-course-statuschecker/0.1"


@dataclass(frozen=True, slots=True)
class StatusResult:
    url: str
    ok: bool
    status_code: int | None
    elapsed_ms: int
    error: str


def check_url(url: str, timeout_seconds: float) -> StatusResult:
    started_at = time.perf_counter()
    request = Request(
        url,
        method="HEAD",
        headers={"User-Agent": USER_AGENT},
    )

    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            elapsed_ms = round((time.perf_counter() - started_at) * 1000)
            return StatusResult(
                url=url,
                ok=True,
                status_code=response.status,
                elapsed_ms=elapsed_ms,
                error="",
            )
    except HTTPError as error:
        elapsed_ms = round((time.perf_counter() - started_at) * 1000)
        return StatusResult(url, False, error.code, elapsed_ms, "http-error")
    except (TimeoutError, URLError, OSError) as error:
        elapsed_ms = round((time.perf_counter() - started_at) * 1000)
        return StatusResult(
            url=url,
            ok=False,
            status_code=None,
            elapsed_ms=elapsed_ms,
            error=error.__class__.__name__,
        )
```

Some servers do not support `HEAD` well. The first version of the capstone can document that limitation. A later version can add an optional GET fallback with strict body-size limits.

## 💻 Concurrent Runner Example

```python
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed


CheckFunction = Callable[[str, float], StatusResult]


def check_urls(
    urls: list[str],
    timeout_seconds: float,
    max_workers: int,
    check_one: CheckFunction = check_url,
) -> list[StatusResult]:
    if max_workers < 1 or max_workers > 50:
        raise ValueError("max_workers must be between 1 and 50")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")

    validated_urls = [validate_url(url) for url in urls]
    results: list[StatusResult] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_url = {
            executor.submit(check_one, url, timeout_seconds): url
            for url in validated_urls
        }

        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                results.append(future.result())
            except Exception as error:
                results.append(
                    StatusResult(
                        url=url,
                        ok=False,
                        status_code=None,
                        elapsed_ms=0,
                        error=f"worker-error:{error.__class__.__name__}",
                    )
                )

    return sorted(results, key=lambda result: result.url)
```

The `check_one` parameter is a test seam. Production code can use real network checks. Unit tests can pass a fake checker.

## 💻 Formatting Example

Keep formatting separate from checking:

```python
def format_result(result: StatusResult) -> str:
    status = "-" if result.status_code is None else str(result.status_code)
    state = "OK" if result.ok else "FAIL"
    error = "-" if not result.error else result.error
    return f"{state} {status} {result.elapsed_ms}ms {error} {result.url}"
```

Do not print response bodies. Do not print request headers. Do not print credentials because validation should reject them before the request starts.

## 🧪 Test Strategy

Unit tests should not depend on public internet access.

```python
import unittest


def fake_check(url: str, timeout_seconds: float) -> StatusResult:
    if "down" in url:
        return StatusResult(url, False, None, 12, "simulated-failure")
    return StatusResult(url, True, 200, 10, "")


class StatusCheckerTests(unittest.TestCase):
    def test_check_urls_uses_fake_checker(self) -> None:
        results = check_urls(
            ["https://example.test/up", "https://example.test/down"],
            timeout_seconds=1,
            max_workers=2,
            check_one=fake_check,
        )

        self.assertEqual([result.ok for result in results], [False, True])

    def test_validate_url_rejects_credentials(self) -> None:
        with self.assertRaises(ValueError):
            validate_url("https://user:secret@example.test")
```

The first assertion depends on sorted URL order. If you sort by URL, `down` appears before `up`. Stable ordering makes tests clear.

## 🔐 Security and Reliability Review

| Area | Review Question |
|---|---|
| Input | Are schemes, hosts, empty lines, and credentials checked? |
| Permission | Are learners told to check only URLs they own or have permission to monitor? |
| Load | Is `max_workers` bounded? |
| Waiting | Does every request have a timeout? |
| Privacy | Are tokens, credentials, headers, and bodies excluded from output? |
| Testing | Can tests run with fake checks and no network? |
| Failure | Do worker exceptions become visible results? |
| Maintainability | Are validation, checking, formatting, and CLI parsing separate? |

## ⚠️ Common Mistakes

- Reading URLs and immediately submitting them without validation.
- Allowing unlimited workers from a CLI argument.
- Using no timeout because the sample websites responded quickly.
- Printing full exception messages that include private paths or URLs.
- Testing only against live websites.
- Mixing CLI parsing, network logic, and output formatting in one large function.
- Treating all non-200 statuses as crashes instead of reportable results.

## 💡 Reminder

A status checker is a network-facing tool. Conservative limits and boring validation are part of the feature set.

## 🧼 Clean-Code Lens

- Keep `validate_url()` pure.
- Keep `check_url()` focused on one URL.
- Keep `check_urls()` focused on coordination.
- Keep formatting in a separate function.
- Keep CLI exit-code decisions explicit.
- Use dataclasses for result records.
- Make tests independent from live internet.

## 🧪 Practice Tasks

1. Create the `statuschecker` project layout.
2. Implement `validate_url()` and tests for accepted and rejected inputs.
3. Implement `StatusResult`, `check_url()`, and `format_result()`.
4. Implement `check_urls()` with bounded `ThreadPoolExecutor` workers.
5. Add a CLI that reads a URL file, validates arguments, prints one line per result, and returns documented exit codes.
6. Write a README with installation, usage, examples, limitations, ethics, and testing instructions.

## ✅ Knowledge Check

1. Why is a thread pool a reasonable fit for `urllib.request` checks?
2. Why should URL validation happen before submitting work to the executor?
3. Why does the runner accept a `check_one` function parameter?
4. What should the tool avoid printing for privacy and security?
5. Why should non-200 HTTP status codes be reported instead of hidden?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: src/statuschecker, tests, README, pyproject
END

TASK 2
BEGIN
  CONSIDER: urlparse, scheme, host, credentials, ValueError tests
END

TASK 3
BEGIN
  CONSIDER: dataclass, urllib.request, timeout, HTTPError, URLError, formatting
END

TASK 4
BEGIN
  CONSIDER: ThreadPoolExecutor, max_workers limit, as_completed, sorted results
END

TASK 5
BEGIN
  CONSIDER: argparse, file reading, exit 0, exit 1, exit 2, no response body
END

TASK 6
BEGIN
  CONSIDER: install, run, sample input, limitations, permission, fake-test strategy
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: blocking I/O, reject bad input early, dependency injection, redact secrets, visible status result
END
```

## 🔗 Resources

- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [OWASP Server Side Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- A useful concurrent tool needs limits, validation, and timeouts.
- `ThreadPoolExecutor` fits blocking URL checks when worker counts are bounded.
- URL input is untrusted input.
- Test seams let unit tests avoid live internet dependency.
- The capstone is strongest when behavior, formatting, CLI, and documentation are separate.

