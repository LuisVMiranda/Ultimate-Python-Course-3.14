from __future__ import annotations

from dataclasses import dataclass


RETRYABLE_STATUSES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class RetryDecision:
    should_retry: bool
    delay_seconds: float
    reason: str


def backoff_delay(attempt: int, base_seconds: float = 0.25, maximum_seconds: float = 4.0) -> float:
    if attempt < 1:
        raise ValueError("attempt must start at 1")
    return min(maximum_seconds, base_seconds * (2 ** (attempt - 1)))


def decide_retry(status_code: int, attempt: int, max_attempts: int) -> RetryDecision:
    if attempt >= max_attempts:
        return RetryDecision(False, 0.0, "attempt budget exhausted")
    if status_code not in RETRYABLE_STATUSES:
        return RetryDecision(False, 0.0, "status is not retryable")
    return RetryDecision(True, backoff_delay(attempt), "retryable status")


def plan_request(statuses: list[int], max_attempts: int) -> list[RetryDecision]:
    decisions: list[RetryDecision] = []
    for attempt, status in enumerate(statuses, start=1):
        decision = decide_retry(status, attempt, max_attempts)
        decisions.append(decision)
        if not decision.should_retry:
            break
    return decisions


def main() -> None:
    for decision in plan_request([429, 503, 200], max_attempts=4):
        print(decision)


if __name__ == "__main__":
    main()
