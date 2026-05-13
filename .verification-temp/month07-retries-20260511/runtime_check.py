from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable
from time import monotonic, sleep
import logging
import unittest

TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}


def should_retry_status(status_code: int) -> bool:
    return status_code in TRANSIENT_STATUS_CODES


class FetchError(Exception):
    """Raised when a URL cannot be fetched successfully."""


class TransientFetchError(FetchError):
    """Raised when a fetch might succeed if tried again."""


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int = 3
    per_attempt_timeout_seconds: float = 2.0
    base_delay_seconds: float = 0.25
    max_delay_seconds: float = 2.0
    max_elapsed_seconds: float = 6.0
    jitter_ratio: float = 0.0

    def validate(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if self.per_attempt_timeout_seconds <= 0:
            raise ValueError("per_attempt_timeout_seconds must be positive")
        if self.base_delay_seconds < 0:
            raise ValueError("base_delay_seconds cannot be negative")
        if self.max_delay_seconds < self.base_delay_seconds:
            raise ValueError("max_delay_seconds must be at least base_delay_seconds")
        if self.max_elapsed_seconds <= 0:
            raise ValueError("max_elapsed_seconds must be positive")
        if not 0.0 <= self.jitter_ratio <= 1.0:
            raise ValueError("jitter_ratio must stay between 0.0 and 1.0")


def compute_backoff_delay(
    policy: RetryPolicy,
    attempt: int,
    *,
    random_fraction: Callable[[], float] = lambda: 0.0,
) -> float:
    uncapped_delay = policy.base_delay_seconds * (2 ** (attempt - 1))
    capped_delay = min(uncapped_delay, policy.max_delay_seconds)
    jitter = capped_delay * policy.jitter_ratio * random_fraction()
    return min(capped_delay + jitter, policy.max_delay_seconds)


def retry_fetch(
    fetch_once: Callable[[float], str],
    policy: RetryPolicy,
    *,
    sleeper: Callable[[float], None] = sleep,
    monotonic_clock: Callable[[], float] = monotonic,
    random_fraction: Callable[[], float] = lambda: 0.0,
    logger: logging.Logger | None = None,
) -> str:
    policy.validate()
    started_at = monotonic_clock()
    last_error: TransientFetchError | None = None

    for attempt in range(1, policy.max_attempts + 1):
        try:
            return fetch_once(policy.per_attempt_timeout_seconds)
        except TransientFetchError as error:
            last_error = error
            elapsed = monotonic_clock() - started_at

            if logger is not None:
                logger.info(
                    "temporary fetch failure on attempt %s after %.2fs",
                    attempt,
                    elapsed,
                )

            if attempt == policy.max_attempts or elapsed >= policy.max_elapsed_seconds:
                break

            delay = compute_backoff_delay(
                policy,
                attempt,
                random_fraction=random_fraction,
            )
            remaining_budget = policy.max_elapsed_seconds - elapsed
            sleeper(min(delay, remaining_budget))

    raise TransientFetchError("Request failed after the retry budget was exhausted") from last_error


def choose_delay_seconds(default_delay: float, retry_after: str | None, max_delay: float) -> float:
    if retry_after is None:
        return min(default_delay, max_delay)

    try:
        requested_delay = float(retry_after)
    except ValueError:
        return min(default_delay, max_delay)

    if requested_delay < 0:
        return min(default_delay, max_delay)

    return min(requested_delay, max_delay)


class RetryFetchTests(unittest.TestCase):
    def test_retries_transient_error_then_succeeds(self) -> None:
        attempts = 0
        recorded_delays: list[float] = []

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise TransientFetchError("temporary failure")
            return f"fresh data after timeout {timeout_seconds}"

        result = retry_fetch(
            fake_fetch,
            RetryPolicy(
                max_attempts=3,
                per_attempt_timeout_seconds=1.5,
                base_delay_seconds=0.5,
            ),
            sleeper=recorded_delays.append,
        )

        self.assertEqual(result, "fresh data after timeout 1.5")
        self.assertEqual(attempts, 2)
        self.assertEqual(recorded_delays, [0.5])

    def test_does_not_retry_permanent_error(self) -> None:
        attempts = 0

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            raise FetchError("HTTP request failed with status 401")

        with self.assertRaises(FetchError):
            retry_fetch(
                fake_fetch,
                RetryPolicy(max_attempts=3),
                sleeper=lambda delay: None,
            )

        self.assertEqual(attempts, 1)

    def test_stops_when_total_budget_is_spent(self) -> None:
        attempts = 0
        recorded_delays: list[float] = []
        clock_values = iter([100.0, 100.6])

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            raise TransientFetchError("temporary failure")

        with self.assertRaises(TransientFetchError):
            retry_fetch(
                fake_fetch,
                RetryPolicy(max_attempts=3, max_elapsed_seconds=0.5),
                sleeper=recorded_delays.append,
                monotonic_clock=lambda: next(clock_values),
            )

        self.assertEqual(attempts, 1)
        self.assertEqual(recorded_delays, [])

    def test_backoff_caps_and_jitter_stays_bounded(self) -> None:
        policy = RetryPolicy(base_delay_seconds=0.5, max_delay_seconds=1.0, jitter_ratio=0.25)
        delay = compute_backoff_delay(policy, 3, random_fraction=lambda: 1.0)
        self.assertEqual(delay, 1.0)

    def test_retry_after_caps_invalid_or_large_values(self) -> None:
        self.assertEqual(choose_delay_seconds(0.5, None, 2.0), 0.5)
        self.assertEqual(choose_delay_seconds(0.5, "bad", 2.0), 0.5)
        self.assertEqual(choose_delay_seconds(0.5, "10", 2.0), 2.0)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RetryFetchTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
