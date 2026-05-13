# 06 - Robust API Data Fetcher Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small resilient API fetcher project.
- Validate settings and secrets before a request starts.
- Fetch JSON with HTTPS, host allowlisting, timeouts, and bounded retries.
- Save and load a last-good cache safely.
- Define tests and quality gates for a portfolio-ready reliability project.

## 🧠 Layman Explanation

An API data fetcher is like a careful courier. It knows which building it is allowed to visit, carries the right badge, waits only a reasonable amount of time, tries again if the elevator is temporarily broken, and keeps the last confirmed delivery note in case today's trip fails.

The professional part is not calling an API once. The professional part is controlling what can be fetched, how long the program waits, when it retries, and what it tells the user when fresh data is unavailable.

> Mental model: reliable fetchers make outside failure bounded, visible, and testable.

## 🌍 Why This Matters

API fetching appears in backend work, automation, data pipelines, DevOps, cybersecurity, finance, dashboards, and support tooling. Junior developers are often asked to "pull data from an API," but production-quality fetching requires more than a quick request.

This capstone proves the learner can combine:

- Exception boundaries.
- Custom errors.
- Configuration validation.
- Secret hygiene.
- Network timeouts.
- Retry policy.
- Cache fallback.
- Tests for failure paths.

## 📚 Project Scope

| Area | Required | Not Required Yet |
|---|---|---|
| Config | TOML file with URL, host, timeout, cache path | Full config framework |
| Secrets | API token from environment variable | Secret manager integration |
| Network | Standard-library HTTPS fetch | Advanced HTTP client features |
| Retry | Bounded attempts for transient failures | Distributed rate-limit coordination |
| Cache | Last-good JSON object | Database persistence |
| Output | Clear result source and summary | Full dashboard |
| Tests | Pure validation and fake fetch behavior | Live API contract tests |

This project should be developed against local fixtures first. A real API can be added later, after the configuration, retry, cache, and error-message behavior is proven without touching the network.

> Capstone boundary: the first portfolio version should make one safe `GET` request, never write to a remote service, and never require a real private token during tests.

### Minimum Viable Version

The first working version should prove one narrow promise:

> Given trusted local settings and a token from the environment, the program either returns fresh JSON from one allowlisted HTTPS endpoint or clearly labels why it is returning last-good cached data.

Do not begin by building a large command-line tool, a dashboard, a scheduler, or a multi-API integration. Those are later improvements. This capstone is about reliability boundaries.

| Version | Include | Exclude |
|---|---|---|
| Minimum viable version | Settings loader, token loader, URL validation, one fetch function, retry wrapper, cache save/load, tests | Live account setup, database storage, background jobs |
| Portfolio version | CLI wrapper, README, sample settings, privacy notes, failure-mode table, test report | Real credentials, private payloads, uncontrolled endpoints |
| Production version | Secret manager, observability platform, rate-limit coordination, API contract monitoring | Out of scope for this beginner month |

## 🗂️ Suggested Project Layout

```text
api_fetcher/
  config.py
  errors.py
  fetcher.py
  cache.py
  app.py
  settings.example.toml
  test_app.py
  test_config.py
  test_fetcher.py
  test_cache.py
  README.md
```

Keep the first version small. The goal is reliable boundaries, not a large framework.

## 🧭 Architecture Contract

| Module | Owns | Must Not Own |
|---|---|---|
| `config.py` | TOML parsing, environment-token loading, settings validation | Network calls |
| `errors.py` | Small custom exception classes | Logging policy or program exit |
| `fetcher.py` | Request construction, response decoding, retry policy | Cache storage |
| `cache.py` | Cache path validation, JSON save/load, stale-data checks | API tokens |
| `app.py` | High-level coordination and user-facing summaries | Low-level parsing details |
| Tests | Fake fetchers, temporary cache folders, behavior assertions | Live API credentials |

This contract matters because reliability code becomes difficult to reason about when every function knows about every concern. If `fetcher.py` reads environment variables, writes cache files, and prints user messages, tests become fragile and secrets are easier to leak.

## 💻 Core Models And Errors

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class ConfigurationError(Exception):
    """Raised when settings or required environment variables are invalid."""


class FetchError(Exception):
    """Raised when fresh API data cannot be fetched."""


class TransientFetchError(FetchError):
    """Raised when fresh data might succeed if requested again later."""


class CacheError(Exception):
    """Raised when fallback cache data cannot be used."""


@dataclass(frozen=True, slots=True)
class FetcherSettings:
    api_url: str
    allowed_host: str
    cache_path: Path
    timeout_seconds: float
    max_attempts: int
    token_env_name: str = "PYCOURSE_API_TOKEN"
    max_response_bytes: int = 1_000_000
    cache_max_age_seconds: int = 3_600


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int
    base_delay_seconds: float = 0.25
    max_delay_seconds: float = 2.0


@dataclass(frozen=True, slots=True)
class FetchResult:
    data: dict[str, Any]
    source: str
    detail: str = ""
```

The error classes separate configuration, fresh fetch, and fallback failures. The data classes make the program's decisions visible: settings describe what is allowed, retry policy describes how much patience the program has, and `FetchResult` tells the caller whether the data is fresh or cached. `FetchResult.detail` is optional because most beginner programs only need `fresh` or `cache`, but it gives the capstone a safe place to report `"using last good cache"` without printing private payload data.

| Error Type | Example Cause | Safe User Message |
|---|---|---|
| `ConfigurationError` | Missing token environment variable | "Required setting is missing." |
| `FetchError` | Authentication failure or invalid JSON response | "Fresh data could not be accepted." |
| `TransientFetchError` | Timeout, HTTP 503, temporary DNS issue | "Fresh data is temporarily unavailable." |
| `CacheError` | Missing, corrupt, stale, or non-object cache | "No usable fallback cache is available." |

## ⚙️ Safe Configuration Shape

```toml
api_url = "https://api.example.com/products"
allowed_host = "api.example.com"
cache_path = "cache/products.json"
timeout_seconds = 5.0
max_attempts = 3
token_env_name = "PYCOURSE_API_TOKEN"
max_response_bytes = 1000000
cache_max_age_seconds = 3600
```

The API token value is not in TOML. The app reads the value from an environment variable such as `PYCOURSE_API_TOKEN`. The TOML file may name the variable to read, but it must not contain the secret itself.

```python
import os
import tomllib


def load_token(env_name: str) -> str:
    token = os.environ.get(env_name, "").strip()
    if not token:
        raise ConfigurationError(f"Required environment variable is missing: {env_name}")
    return token


def load_settings(path: Path) -> FetcherSettings:
    try:
        raw_settings = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ConfigurationError("Settings file could not be loaded") from error

    settings = FetcherSettings(
        api_url=str(raw_settings.get("api_url", "")),
        allowed_host=str(raw_settings.get("allowed_host", "")),
        cache_path=Path(str(raw_settings.get("cache_path", ""))),
        timeout_seconds=float(raw_settings.get("timeout_seconds", 0)),
        max_attempts=int(raw_settings.get("max_attempts", 0)),
        token_env_name=str(raw_settings.get("token_env_name", "PYCOURSE_API_TOKEN")),
        max_response_bytes=int(raw_settings.get("max_response_bytes", 1_000_000)),
        cache_max_age_seconds=int(raw_settings.get("cache_max_age_seconds", 3_600)),
    )

    validate_settings(settings)
    return settings
```

`load_settings()` converts raw TOML values into a typed dataclass, then validates the finished object. That keeps parsing separate from policy.

```python
def validate_settings(settings: FetcherSettings) -> None:
    validate_api_url(settings.api_url, settings.allowed_host)

    if settings.timeout_seconds <= 0 or settings.timeout_seconds > 30:
        raise ConfigurationError("timeout_seconds must be greater than 0 and at most 30")
    if not 1 <= settings.max_attempts <= 5:
        raise ConfigurationError("max_attempts must be between 1 and 5")
    if settings.max_response_bytes <= 0 or settings.max_response_bytes > 5_000_000:
        raise ConfigurationError("max_response_bytes is outside the beginner capstone limit")
    if settings.cache_max_age_seconds < 0:
        raise ConfigurationError("cache_max_age_seconds cannot be negative")
    if not settings.token_env_name.isidentifier():
        raise ConfigurationError("token_env_name must look like an environment variable name")
```

The numeric caps are intentionally conservative. Learners can change them later, but the first version should avoid unbounded waits, retry storms, and oversized responses.

Keep token loading separate from settings loading. That makes it harder to accidentally commit a secret and easier to test missing-secret behavior without printing the secret value.

## 🔐 URL Validation

```python
from urllib.parse import urlparse


def validate_api_url(url: str, allowed_host: str) -> None:
    parsed = urlparse(url)
    expected_host = allowed_host.strip().lower()

    if parsed.scheme != "https":
        raise ConfigurationError("api_url must use https")
    if not expected_host:
        raise ConfigurationError("allowed_host is required")
    if parsed.username or parsed.password:
        raise ConfigurationError("api_url must not contain credentials")
    if (parsed.hostname or "").lower() != expected_host:
        raise ConfigurationError("api_url host is not allowlisted")
    if not parsed.path or parsed.path == "/":
        raise ConfigurationError("api_url must include a specific resource path")
```

This prevents the configuration from pointing the fetcher at an arbitrary host. It also rejects credentials embedded in the URL because URLs are too easy to log, paste into tickets, or leak through screenshots.

For this beginner capstone, host allowlisting is exact. Do not silently allow every subdomain of a trusted domain unless you can explain the security boundary and test it.

## 🌐 Fetch JSON Once

```python
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}


def fetch_json_once(
    url: str,
    token: str,
    timeout_seconds: float,
    max_response_bytes: int,
) -> dict[str, Any]:
    if not token.strip():
        raise ConfigurationError("API token is required")

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
        },
    )

    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            payload = response.read(max_response_bytes + 1)
    except HTTPError as error:
        if error.code in TRANSIENT_STATUS_CODES:
            raise TransientFetchError(f"Transient HTTP failure: {error.code}") from error
        raise FetchError(f"Permanent HTTP failure: {error.code}") from error
    except URLError as error:
        raise TransientFetchError("Network failure before a valid response") from error

    if len(payload) > max_response_bytes:
        raise FetchError("Response body exceeded the configured size limit")

    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise FetchError("Response body was not valid UTF-8 JSON") from error

    if not isinstance(data, dict):
        raise FetchError("Response JSON must be an object")

    return data
```

The token is sent in a header but never printed. The function validates that the JSON is an object because the rest of this beginner project expects object-like data. The response-size limit protects a small learning tool from accidentally reading an unexpectedly large body into memory.

Do not test this function against a live service first. Build a fake opener or isolate the parsing/HTTP-status behavior so the tests can prove what should happen for valid JSON, invalid JSON, transient HTTP errors, permanent HTTP errors, and oversized payloads.

### Safe Logging Boundary

```python
import logging


logger = logging.getLogger(__name__)


def log_fetch_failure(error: Exception, *, source: str) -> None:
    logger.warning(
        "API fetch failed",
        extra={
            "error_type": type(error).__name__,
            "source": source,
        },
    )
```

Do not log the token, the full URL with query parameters, or the raw response body. Logs are often copied into tickets, chat tools, CI output, or support systems.

## 🔁 Retry Fresh Fetch

```python
from collections.abc import Callable
from time import sleep


def fetch_with_retries(
    fetch_once: Callable[[], dict[str, Any]],
    policy: RetryPolicy,
    sleep_seconds: Callable[[float], None] = sleep,
) -> dict[str, Any]:
    if policy.max_attempts < 1:
        raise ConfigurationError("max_attempts must be at least 1")
    if policy.base_delay_seconds < 0 or policy.max_delay_seconds < 0:
        raise ConfigurationError("retry delays cannot be negative")

    last_error: TransientFetchError | None = None

    for attempt in range(1, policy.max_attempts + 1):
        try:
            return fetch_once()
        except TransientFetchError as error:
            last_error = error
            if attempt == policy.max_attempts:
                break
            delay = min(policy.base_delay_seconds * attempt, policy.max_delay_seconds)
            sleep_seconds(delay)

    raise TransientFetchError("Fresh fetch failed after all retry attempts") from last_error
```

The `sleep_seconds` parameter is not cleverness. Production code uses `time.sleep`, while tests pass a fake function that records planned delays without making the test suite wait.

| Retry Decision | Should Retry? | Why |
|---|---:|---|
| HTTP 429 | Yes, within a small budget | The service is asking for slower behavior. |
| HTTP 503 | Yes, within a small budget | The service may recover soon. |
| HTTP 401 | No | Credentials or permissions must be fixed. |
| Invalid JSON | No | Repeating the same response probably will not fix parsing. |
| Local validation error | No | The bug is in local settings or assumptions. |

## 💾 Cache Save And Load

```python
from datetime import UTC, datetime


def validate_cache_path(cache_root: Path, path: Path) -> Path:
    root = cache_root.resolve()
    candidate = (root / path).resolve() if not path.is_absolute() else path.resolve()

    if root != candidate and root not in candidate.parents:
        raise ConfigurationError("cache_path must stay inside the cache root")
    if candidate.suffix != ".json":
        raise ConfigurationError("cache_path must end with .json")

    return candidate


def build_cache_record(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "saved_at": datetime.now(UTC).isoformat(),
        "data": data,
    }


def save_cache(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary_path.write_text(
            json.dumps(build_cache_record(data), indent=2, sort_keys=True, allow_nan=False),
            encoding="utf-8",
        )
        temporary_path.replace(path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def load_cache(path: Path, max_age_seconds: int) -> dict[str, Any]:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CacheError(f"Could not load cache: {path.name}") from error

    if not isinstance(record, dict) or not isinstance(record.get("data"), dict):
        raise CacheError(f"Cache must contain a JSON object: {path.name}")

    saved_at_text = record.get("saved_at")
    if not isinstance(saved_at_text, str):
        raise CacheError(f"Cache is missing saved_at: {path.name}")

    saved_at = datetime.fromisoformat(saved_at_text)
    age_seconds = (datetime.now(UTC) - saved_at).total_seconds()
    if age_seconds > max_age_seconds:
        raise CacheError(f"Cache is too old: {path.name}")

    return record["data"]
```

The cache uses JSON because it is easy to inspect and available in the standard library. The record stores metadata around the payload so cached data can be labeled and freshness can be checked.

`allow_nan=False` is important in teaching material. It prevents `NaN` and infinity values from being written as if they were ordinary portable JSON values.

Cache writes are still not a complete multi-process locking system. If two copies of the program write the same cache at the same time, the last replace can win. That is acceptable for this beginner capstone only if the README names it as a known limit.

## 🧩 Coordinator

```python
def get_api_data(settings: FetcherSettings, token: str) -> FetchResult:
    validate_api_url(settings.api_url, settings.allowed_host)
    policy = RetryPolicy(max_attempts=settings.max_attempts)

    def fetch_once() -> dict[str, Any]:
        return fetch_json_once(
            settings.api_url,
            token,
            settings.timeout_seconds,
            settings.max_response_bytes,
        )

    try:
        fresh_data = fetch_with_retries(fetch_once, policy)
    except TransientFetchError as error:
        log_fetch_failure(error, source="fresh")
        cached_data = load_cache(settings.cache_path, settings.cache_max_age_seconds)
        return FetchResult(
            data=cached_data,
            source="cache",
            detail="fresh fetch failed; using labeled last-good cache",
        )

    save_cache(settings.cache_path, fresh_data)
    return FetchResult(
        data=fresh_data,
        source="fresh",
        detail="fresh data fetched and cache updated",
    )
```

The coordinator is the only place that decides to fall back to cache. That makes the recovery policy easier to review.

The coordinator should not catch every exception. A configuration failure should fail fast before any fetch starts. A permanent fetch failure, such as authentication rejection, should not quietly fall back to cache unless the project requirements explicitly say stale data is acceptable for that case.

## 🧪 Minimum Tests

```python
import unittest


class UrlValidationTests(unittest.TestCase):
    def test_rejects_non_https_url(self) -> None:
        with self.assertRaises(ConfigurationError):
            validate_api_url("http://api.example.com/products", "api.example.com")

    def test_rejects_unexpected_host(self) -> None:
        with self.assertRaises(ConfigurationError):
            validate_api_url("https://evil.example/products", "api.example.com")


class RetryTests(unittest.TestCase):
    def test_eventual_success_returns_data(self) -> None:
        attempts = {"count": 0}
        delays: list[float] = []

        def flaky_fetch() -> dict[str, str]:
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise TransientFetchError("temporary failure")
            return {"status": "ok"}

        policy = RetryPolicy(
            max_attempts=2,
            base_delay_seconds=0.1,
            max_delay_seconds=1.0,
        )

        result = fetch_with_retries(flaky_fetch, policy, delays.append)

        self.assertEqual(result, {"status": "ok"})
        self.assertEqual(attempts["count"], 2)
        self.assertEqual(delays, [0.1])

    def test_retry_records_delays_without_sleeping(self) -> None:
        delays: list[float] = []

        def always_fails() -> dict[str, str]:
            raise TransientFetchError("temporary failure")

        policy = RetryPolicy(
            max_attempts=3,
            base_delay_seconds=0.25,
            max_delay_seconds=1.0,
        )

        with self.assertRaises(TransientFetchError):
            fetch_with_retries(always_fails, policy, delays.append)

        self.assertEqual(delays, [0.25, 0.5])
```

Add tests for cache loading, invalid cache JSON, fallback source labels, missing token, and settings validation.

Portfolio-quality tests should also check that error messages do not include token values, private absolute paths, raw response bodies, or full configured URLs with query strings.

### Failure-Path Test Matrix

| Behavior | Test Without Live Internet |
|---|---|
| Missing token is rejected safely | Clear the environment variable during the test and assert the message names only the variable |
| Invalid TOML is rejected | Write malformed TOML to a temporary file |
| Non-HTTPS URL is rejected | Call `validate_api_url()` directly |
| Credential-in-URL is rejected | Use `https://user:pass@api.example.com/products` |
| Transient failure retries | Pass a fake function that fails once, then succeeds |
| Permanent HTTP failure does not retry | Simulate or wrap permanent failure as `FetchError` |
| Cache fallback is labeled | Fake fresh fetch failure and provide a valid cache record |
| Corrupt cache is rejected | Write invalid JSON to a temporary cache file |
| Expired cache is rejected | Create a cache record with an old `saved_at` value |
| Logs hide secrets | Capture logs and assert token text is absent |

## 🔎 Capstone Review Rubric

| Review Area | Strong Evidence | Weak Evidence |
|---|---|---|
| Boundaries | Config, fetch, cache, and app coordination are separate | One large script owns everything |
| Safety | HTTPS, host allowlist, timeout, size cap, token env var | Fetches arbitrary URLs or logs secrets |
| Reliability | Transient and permanent failures are treated differently | Every exception is retried or ignored |
| Testing | Fake fetchers and temporary cache folders cover failure paths | Only a manual live API run exists |
| Communication | README states run steps, limits, and privacy policy | README only says "run the script" |
| Maintainability | Functions are small and named after one job | Hidden globals and print-heavy logic |

Use this rubric before calling the capstone portfolio-ready. A reliable project is not just code that works once; it is code whose failure behavior can be explained and reviewed.

## 📊 Build Plan

| Step | Build | Prove It Works |
|---|---|---|
| 1 | Errors and dataclasses | Construct settings and results in tests |
| 2 | TOML settings loader | Valid, missing, and invalid settings tests |
| 3 | Environment token loader | Missing variable test without printing value |
| 4 | URL validator | HTTPS and host allowlist tests |
| 5 | One-shot fetch function | Fake or isolated tests around parsing behavior |
| 6 | Retry function | Fake flaky fetch tests |
| 7 | Cache save/load | Temporary directory tests, corrupt-cache tests, expired-cache tests |
| 8 | Coordinator | Fresh success and cache fallback tests |
| 9 | CLI wrapper | Parse paths and variable names without doing work during import |
| 10 | README | Document run, test, privacy, and known limits |

Do not skip the README. A hiring reviewer should be able to tell what is intentionally supported, what is intentionally out of scope, and how the project avoids leaking credentials.

### CLI Boundary

The command-line wrapper should stay thin. It should parse file paths and optional names, call the application function, print a short safe summary, and return a useful exit code.

```python
import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch allowlisted API data safely.")
    parser.add_argument("--settings", default="settings.example.toml")
    parser.add_argument("--token-env", default="PYCOURSE_API_TOKEN")
    return parser
```

Do not start network work at import time. That makes the project testable and avoids surprising side effects when another file imports `app.py`.

## 🔐 Security, Privacy, And Correctness Requirements

| Requirement | Reason |
|---|---|
| Require HTTPS | Avoid teaching plaintext API calls |
| Allowlist the host | Prevent arbitrary configured fetch targets |
| Keep token in environment | Avoid committing secrets |
| Never log token or raw payload | Protect credentials and private data |
| Set request timeout | Prevent indefinite hanging |
| Limit response size | Avoid accidental memory blowups |
| Limit retry attempts | Avoid runaway traffic |
| Do not retry unsafe writes | Prevent duplicate side effects |
| Label cache fallback | Avoid pretending stale data is fresh |
| Keep cache under a known folder | Avoid overwriting unrelated files |
| Test failure paths | Reliability code must work under failure |
| Reject credentials in URLs | Keep secrets out of config files and logs |
| Keep logs structured and minimal | Make incidents debuggable without leaking private data |

## ⚠️ Common Mistakes

- Starting with a live API before pure validation is tested.
- Committing a real token in a config file.
- Fetching whatever URL the config provides.
- Retrying forever or retrying authentication failures.
- Saving invalid fresh data as a good cache.
- Returning cached data without a source label.
- Logging full response bodies while debugging.
- Treating a stale cache as proof that the API is healthy.
- Letting tests depend on the current internet connection.
- Catching `Exception` in the coordinator and hiding real programming mistakes.
- Sleeping in tests instead of injecting a fake sleep function.
- Letting a CLI wrapper contain all business logic.

## 💡 Reminder

The capstone is successful when failure behavior is boring, bounded, and explainable.

## 🧼 Clean-Code Lens

- Keep settings loading, URL validation, fetching, caching, and coordination in separate modules.
- Keep exception classes small and meaningful.
- Test pure policy functions before edge integrations.
- Inject fake fetch functions in retry tests.
- Inject fake `sleep_seconds` functions in retry tests so the suite stays fast.
- Make stale data visible through a result source.
- Keep the README honest about what is and is not production-ready.
- Prefer data objects for policy over scattered numbers.
- Keep network, cache, and CLI side effects at the edges.

## 🧯 Debugging And Review Guide

When the capstone fails, investigate in this order:

1. Settings loaded: confirm the TOML file path and required keys.
2. Token loaded: confirm the environment variable exists without printing the value.
3. URL approved: confirm the scheme, host, and credential checks.
4. Fresh fetch attempted: confirm timeout, transient/permanent classification, and retry count.
5. Cache fallback attempted: confirm the cache file exists, is valid JSON, and is not too old.
6. User message safe: confirm the output labels the source and avoids private values.

| Review Question | Strong Evidence |
|---|---|
| Can a reviewer find the only fallback decision? | `get_api_data()` owns cache fallback |
| Can tests prove retries without waiting? | Fake sleep function records delays |
| Can tests prove no live API is needed? | Fake fetch functions cover success and failure |
| Can a learner explain stale data risk? | `FetchResult.source` and `detail` are visible |
| Can logs be shared safely? | Captured logs omit tokens, raw URLs, and payloads |

## 🧪 Practice Tasks

1. Create the suggested project layout.
2. Implement settings loading and token loading with safe errors.
3. Implement URL validation for HTTPS and allowlisted host.
4. Implement cache save/load with JSON object validation.
5. Implement retry behavior with fake flaky fetch tests.
6. Implement the coordinator and document the cache fallback policy.
7. Add a response-size limit and test that oversized payloads fail safely.
8. Add a README section named "Known Limits" that explains no live API tests are required for the beginner version.
9. Review every user-facing error message and remove secrets, raw payloads, and private absolute paths.
10. Add an expired-cache test using a deliberately old `saved_at` value.
11. Add a log-safety test that proves a fake token never appears in captured logs.

## ✅ Knowledge Check

1. Why should URL validation happen before fetching?
2. Why is an environment variable safer than a committed token file for this project?
3. Why should the retry function accept a fake fetch function in tests?
4. What does the `source` field in `FetchResult` protect against?
5. Why should cache loading errors not be ignored?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: config, errors, fetcher, cache, app, tests, sample settings
END

TASK 2
BEGIN
  CONSIDER: tomllib, os.environ, missing names, no secret values
END

TASK 3
BEGIN
  CONSIDER: urlparse, https scheme, hostname equals allowlist, no credentials
END

TASK 4
BEGIN
  CONSIDER: json, dict validation, tmp write, replace, allow_nan false, CacheError
END

TASK 5
BEGIN
  CONSIDER: attempts counter, fake sleep_seconds, RetryPolicy, TransientFetchError, final success, final failure
END

TASK 6
BEGIN
  CONSIDER: fresh first, save cache, except transient fetch, load cache, source label
END

TASK 7
BEGIN
  CONSIDER: max_response_bytes, read limit plus one, FetchError, no payload logging
END

TASK 8
BEGIN
  CONSIDER: supported scope, no live credentials, local fixtures, known limits
END

TASK 9
BEGIN
  CONSIDER: token redaction, path privacy, query strings, safe summaries
END

TASK 10
BEGIN
  CONSIDER: saved_at, current time, max_age_seconds, CacheError
END

TASK 11
BEGIN
  CONSIDER: captured logs, fake token, absent secret, error_type only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: SSRF prevention, repository leak, deterministic tests, stale data visibility, invalid fallback, response-size cap, log safety
END
```

## 🔗 Resources

- [Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Python 3.14 `urllib.error` documentation](https://docs.python.org/3.14/library/urllib.error.html)
- [Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)

## 🧭 Takeaways

- Robust API fetching is mostly boundary design.
- Configuration and secrets should be loaded and validated before use.
- Network calls need HTTPS, host controls, timeouts, and bounded retries.
- Cache fallback must be labeled as cache.
- Failure paths deserve tests just as much as success paths.
- A portfolio capstone is stronger when it documents limits honestly.
