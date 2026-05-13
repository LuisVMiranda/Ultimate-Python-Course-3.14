# 05 - Resource Management, Recovery, and Fallbacks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain recovery and fallback behavior in everyday language.
- Protect local files during updates.
- Use a last-good cache honestly.
- Design logs that preserve useful evidence without leaking private data.
- Write tests for recovery paths.

## 🧠 Layman Explanation

A fallback is a backup plan. If the fresh data cannot arrive, the program may use the last known good data. That can be helpful, but only if the program tells the truth: the data is cached, older, and not guaranteed fresh.

Recovery is not magic. It is a planned response to a known failure.

> Mental model: a fallback is useful only when it is labeled, limited, and safer than stopping.

## 🌍 Why This Matters

Many real programs need graceful failure:

- A dashboard can show cached metrics when the API is temporarily down.
- An automation script can keep the previous report when a fresh fetch fails.
- A CLI tool can save partial progress before stopping.
- A data importer can skip invalid optional records but stop on corrupt totals.

The danger is pretending stale or partial data is fresh. Professional tools make the recovery state visible.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Recovery | Planned response after failure | Use cache after timeout |
| Fallback | Backup option | Last good JSON file |
| Last-good cache | Stored successful result | Offline report support |
| Atomic-ish write | Write temp file, then replace target | Avoid half-written cache |
| Evidence | Safe details for debugging | Counts, categories, status |

Recovery should be designed before the failure happens.

## 🧭 Recovery Policy Before Code

Before writing fallback code, decide the policy in plain language. A policy prevents the program from making a panic decision while already failing.

| Policy Question | Good Beginner Answer | Professional Reason |
|---|---|---|
| What failures may use fallback? | Temporary fetch failures only | Invalid configuration and invalid credentials must be fixed |
| How old may cached data be? | A small, documented maximum age | Very old data can mislead users |
| What shape must cache data have? | A JSON object with expected fields | Corrupt fallback data should not become trusted input |
| How will the user know? | Return or print `source="cache"` | Stale data must be visible |
| What evidence is safe to log? | Error category, cache age, source | Tokens, raw payloads, and private paths stay out of logs |
| What if cache is unusable? | Raise a clear cache error | Fallback failure should not look like success |

> Recovery rule: fall back only when the backup is safer and more honest than continuing without it.

For this lesson, keep the recovery policy narrow:

1. Try fresh data first.
2. Validate fresh data before saving it as the new last-good cache.
3. Use cache only after a transient failure.
4. Reject missing, corrupt, or expired cache.
5. Label every fallback result.
6. Keep diagnostics useful but private.

## 💻 Code Example: Save JSON Safely

```python
import json
from pathlib import Path
from typing import Any


def save_json_cache(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    serialized = json.dumps(
        data,
        indent=2,
        sort_keys=True,
        allow_nan=False,
    )

    try:
        temporary_path.write_text(serialized, encoding="utf-8")
        temporary_path.replace(path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
```

The program writes a temporary file first, then replaces the cache. If writing fails halfway, the old cache is less likely to be damaged.

This is sometimes called an atomic-ish write in beginner material. The word "ish" matters. `Path.replace()` gives a strong replace operation on the same filesystem, but real systems can still fail because of permissions, disk errors, antivirus locks, network drives, or a crash at a bad moment. Professional code still tests the recovery path and keeps errors visible.

`allow_nan=False` also matters. Python can represent special floating-point values such as `nan`, but strict JSON systems may reject them. A cache should be boring and portable.

## 🧾 Realistic Example: Cache Fallback Result

```python
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class FetchResult:
    data: dict[str, Any]
    source: str
    cache_age_seconds: int | None = None


class CacheReadError(Exception):
    """Raised when cached data cannot be used."""


class TransientFetchError(Exception):
    """Raised when fresh data might succeed if requested again later."""


def validate_payload(data: object) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise CacheReadError("Cached payload must be a JSON object")
    if "items" not in data:
        raise CacheReadError("Cached payload is missing required items")
    if not isinstance(data["items"], list):
        raise CacheReadError("Cached items must be a list")
    return data


def load_json_cache(path: Path) -> dict[str, Any]:
    try:
        raw_text = path.read_text(encoding="utf-8")
        decoded = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as error:
        raise CacheReadError(f"Could not load cache: {path.name}") from error

    return validate_payload(decoded)


def fetch_with_cache_fallback(fetch_fresh, cache_path: Path) -> FetchResult:
    try:
        fresh_data = fetch_fresh()
    except TransientFetchError:
        cached_data = load_json_cache(cache_path)
        return FetchResult(data=cached_data, source="cache")

    save_json_cache(cache_path, fresh_data)
    return FetchResult(data=fresh_data, source="fresh")
```

This function labels where the result came from. It falls back only for transient fetch failures. Permanent failures, such as invalid credentials, should stay visible instead of being hidden behind stale cache data.

The example is intentionally small, but it already shows a professional habit: validation is a separate function. That makes it easier to test corrupt cache data without running the whole fetcher.

## 🕒 Cache Freshness And Metadata

A last-good cache is useful only while it is still reasonable for the decision being made. A weather dashboard, inventory report, incident summary, or finance-like reconciliation may all have different freshness rules.

| Use Case | Possible Maximum Age | Why |
|---|---:|---|
| Learning demo | 1 day | Keeps examples simple |
| Status dashboard | 5 minutes | Operators need recent signals |
| Weekly report draft | 7 days | Older data may still help a writer |
| Money-like calculation | Usually no silent fallback | Correctness and auditability matter |
| Security alert review | Usually no silent fallback | Missing current evidence can mislead responders |

One beginner-friendly approach is to store metadata beside the payload.

```python
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class CacheRecord:
    saved_at: int
    payload: dict[str, Any]


def build_cache_record(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "saved_at": int(time.time()),
        "payload": payload,
    }


def read_cache_record(path: Path, max_age_seconds: int) -> CacheRecord:
    try:
        decoded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CacheReadError(f"Could not read cache: {path.name}") from error

    if not isinstance(decoded, dict):
        raise CacheReadError("Cache record must be a JSON object")
    if not isinstance(decoded.get("saved_at"), int):
        raise CacheReadError("Cache record is missing saved_at")
    if not isinstance(decoded.get("payload"), dict):
        raise CacheReadError("Cache record is missing payload")

    age_seconds = int(time.time()) - decoded["saved_at"]
    if age_seconds > max_age_seconds:
        raise CacheReadError("Cache record is expired")

    return CacheRecord(
        saved_at=decoded["saved_at"],
        payload=decoded["payload"],
    )
```

This code does not solve every clock problem. System clocks can change, and distributed systems need stronger time handling. For a beginner local tool, though, this is enough to teach the habit: cache age is a rule, not a guess.

## 🪵 Safe Logging Evidence

| Log Detail | Safe? | Better Practice |
|---|---:|---|
| Attempt number | Yes | `attempt=2` |
| Status category | Yes | `transient_http_error` |
| Full token | No | Never log |
| Full URL with query | Risky | Log host or endpoint name |
| Raw response body | Risky | Log size or schema result |
| Cache file base name | Usually | Avoid full private path |

Logs should help diagnosis without becoming a second data leak.

## 📋 Recovery Report Object

Many beginner programs print too early. A cleaner design returns a small report object, then lets the CLI or user interface decide how to display it.

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RecoveryReport:
    source: str
    stale: bool
    message: str


def build_recovery_report(result: FetchResult) -> RecoveryReport:
    if result.source == "fresh":
        return RecoveryReport(
            source="fresh",
            stale=False,
            message="Fresh data loaded successfully.",
        )
    return RecoveryReport(
        source="cache",
        stale=True,
        message="Fresh data was unavailable; using labeled cached data.",
    )
```

This keeps user communication separate from the fallback decision. It also makes tests simpler because a test can inspect `source` and `stale` without scraping printed text.

## 🛠️ Recovery Decision Table

| Failure | Recovery Option | Stop Instead When |
|---|---|---|
| Temporary API timeout | Use last-good cache | Cache is missing or invalid |
| Missing optional cache | Fetch fresh data | Fresh fetch also fails |
| Invalid config | Stop early | Always stop; config must be fixed |
| Invalid token | Stop and rotate/check token | Do not retry blindly |
| Half-written output | Keep old file if possible | Output integrity is unknown |

Fallbacks are strongest when they are narrow and explicit.

## 🔐 Safety And Reliability Lens

Recovery paths are easy to under-test because they happen only when things fail. Treat them as first-class behavior:

- Test fresh success.
- Test fresh failure with valid cache.
- Test fresh failure with missing cache.
- Test corrupt cache.
- Test that fallback results are labeled.
- Test that error messages avoid secret values.

## 🧪 Testing Recovery Paths

Recovery code needs tests that force failure on purpose. Do not wait for a real API, real disk problem, or real private folder to fail during practice.

```python
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class CacheFallbackTests(unittest.TestCase):
    def test_uses_labeled_cache_after_transient_failure(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            cache_path = Path(temporary_directory) / "last-good.json"
            save_json_cache(cache_path, {"items": ["cached"]})

            def failing_fetch() -> dict[str, object]:
                raise TransientFetchError("temporary outage")

            result = fetch_with_cache_fallback(failing_fetch, cache_path)

        self.assertEqual(result.source, "cache")
        self.assertEqual(result.data, {"items": ["cached"]})

    def test_rejects_corrupt_cache_after_transient_failure(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            cache_path = Path(temporary_directory) / "last-good.json"
            cache_path.write_text("not json", encoding="utf-8")

            def failing_fetch() -> dict[str, object]:
                raise TransientFetchError("temporary outage")

            with self.assertRaises(CacheReadError):
                fetch_with_cache_fallback(failing_fetch, cache_path)
```

These tests use a temporary directory so they do not touch real learner files. They also prove the uncomfortable behavior: a fallback can fail too.

## 🧯 Resource Ownership

Resource management is not only about files. A program may own a file handle, network response, lock, database connection, temporary directory, or partially written output. The rule is the same: make ownership visible and cleanup predictable.

| Resource | Good Habit | Bad Habit |
|---|---|---|
| Open file | Use `with path.open(...)` | Leave file handles open |
| Temporary folder | Use `TemporaryDirectory()` in tests | Reuse a messy global folder |
| Cache write | Write temporary file, then replace | Overwrite good cache first |
| Network response | Use a context manager | Read without guaranteed close |
| Lock or shared state | Keep critical section tiny | Hold locks while doing slow work |

Even if this lesson is not a concurrency lesson, it should teach race-condition awareness. If two processes write the same cache at the same time, one may replace the other's data. Beginner tools can document "one process at a time." Professional tools may need file locking, separate cache names, or a database.

## ⚠️ Common Mistakes

- Using cached data without telling the user.
- Overwriting a good cache before a new response is validated.
- Treating corrupt cache as successful fallback.
- Logging full API responses.
- Deleting evidence that would help debugging.
- Writing recovery logic that has no tests.
- Allowing expired cache to silently drive decisions.
- Catching every exception and calling it "fallback."
- Printing private full paths in user-facing error messages.
- Testing only the happy path.

## 💡 Reminder

A fallback should reduce harm. It should not hide the fact that the fresh operation failed.

## 🧼 Clean-Code Lens

- Keep save, load, fetch, and fallback decisions separate.
- Return a result object that labels the source.
- Validate fresh data before saving it as last-good.
- Write cache updates through a temporary file.
- Keep logs structured and safe.
- Test recovery paths with temporary directories and fake fetch functions.
- Keep cache age, cache source, and cache validity as explicit data.
- Document when fallback is forbidden.

## 🧪 Practice Tasks

1. Write a `FetchResult` dataclass with `data` and `source`.
2. Sketch a cache save function that writes to a temporary path before replacing the real cache.
3. Write pseudocode for fresh-fetch success and cache-fallback failure paths.
4. List three safe log fields for a failed fetch.
5. Explain why stale cache data must be labeled.
6. Add a `max_age_seconds` rule to a cache loader.
7. Write a test that proves corrupt cache does not count as success.
8. Write a short README note explaining when your project refuses fallback.
9. Review a cache-writing function and identify where a crash could still cause trouble.

## ✅ Knowledge Check

1. What is the risk of using cached data silently?
2. Why should a program validate fresh data before saving it as last-good?
3. What does writing a temporary file before replacing the cache help prevent?
4. Why is corrupt cache different from missing fresh data?
5. What should tests prove about fallback behavior?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass, dict data, source fresh or cache
END

TASK 2
BEGIN
  CONSIDER: mkdir, tmp path, write json, replace, cleanup
END

TASK 3
BEGIN
  CONSIDER: fresh first, save cache, on transient failure load cache, report invalid cache
END

TASK 4
BEGIN
  CONSIDER: attempt, status category, cache source, no secrets
END

TASK 5
BEGIN
  CONSIDER: stale data, user trust, decision quality
END

TASK 6
BEGIN
  CONSIDER: saved_at, current time, maximum age, expired cache error
END

TASK 7
BEGIN
  CONSIDER: isolated temporary folder, invalid JSON, expect cache error
END

TASK 8
BEGIN
  CONSIDER: transient only, no auth fallback, source label, cache age
END

TASK 9
BEGIN
  CONSIDER: tmp write, replace, permissions, disk full, concurrent writer
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: false freshness, preserve good state, partial write, unusable backup, source labels and failure paths
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)

## 🧭 Takeaways

- Recovery behavior should be planned, labeled, and tested.
- Last-good cache data can help, but stale data must be visible.
- Cache writes should avoid damaging a previous good result.
- Safe logs include categories and counts, not tokens or raw payloads.
- A fallback that hides failure creates new risk.
- Cache freshness and fallback permission are business rules.
- Recovery code deserves forced-failure tests, not only happy-path demos.
