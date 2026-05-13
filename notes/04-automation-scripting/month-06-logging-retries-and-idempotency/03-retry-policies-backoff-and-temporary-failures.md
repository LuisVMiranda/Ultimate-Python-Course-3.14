# Retry Policies, Backoff, and Temporary Failures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when a retry is helpful and when it is harmful.
- Classify transient failures separately from permanent failures.
- Build a retry policy with a maximum attempt count and backoff plan.
- Test retry behavior without sleeping in real time.

## 🧠 Layman Explanation

A retry is like knocking again after a doorbell fails once. It makes sense if the problem is temporary. It does not make sense if you are at the wrong address. Automation needs the same judgment.

> Key mental model: retry temporary uncertainty, not bad instructions.

## 🌍 Why This Matters

Real scripts touch files, APIs, shared drives, and scheduled jobs. Sometimes a file is locked for a moment or a service times out. A retry can make the script more reliable. But uncontrolled retries can hide real bugs, overload a service, duplicate side effects, or make a scheduled job run too long.

| Failure | Retry? | Reason |
|---|---|---|
| Temporary timeout | Usually yes | The next attempt may succeed. |
| File temporarily locked | Usually yes | Another process may release it. |
| Invalid path outside workspace | No | The input is unsafe. |
| Bad JSON schema | No | Repeating will parse the same bad data. |
| Permission denied | Usually no | Needs human or configuration change. |

## 📚 Concept Walkthrough

A retry policy should answer four questions:

1. Which errors are retryable?
2. How many attempts are allowed?
3. How long should the script wait between attempts?
4. What evidence should be logged after each failure?

Backoff means waiting longer after repeated failures. This lesson records planned waits instead of calling `time.sleep()`, so tests stay fast.

## 💻 Code Example

```python
from dataclasses import dataclass


class TransientBackupError(Exception):
    """A temporary backup check failure that may succeed later."""


class PermanentBackupError(Exception):
    """A backup check failure that should not be retried."""


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int
    delays_seconds: tuple[float, ...]

    def delay_for_failure(self, failure_number: int) -> float:
        if failure_number <= 0:
            raise ValueError("failure_number must be positive")
        index = min(failure_number - 1, len(self.delays_seconds) - 1)
        return self.delays_seconds[index]


class FlakyProbe:
    def __init__(self, failures_before_success: int) -> None:
        self.failures_before_success = failures_before_success
        self.calls = 0

    def check(self) -> str:
        self.calls += 1
        if self.calls <= self.failures_before_success:
            raise TransientBackupError("temporary lock")
        return "backup reachable"


def run_with_retries(probe: FlakyProbe, policy: RetryPolicy) -> tuple[str, list[float]]:
    planned_waits: list[float] = []
    for attempt in range(1, policy.max_attempts + 1):
        try:
            return probe.check(), planned_waits
        except TransientBackupError:
            if attempt == policy.max_attempts:
                raise
            planned_waits.append(policy.delay_for_failure(attempt))
    raise RuntimeError("unreachable retry state")


policy = RetryPolicy(max_attempts=4, delays_seconds=(0.1, 0.5, 1.0))
probe = FlakyProbe(failures_before_success=2)
result, waits = run_with_retries(probe, policy)

print(result)
print(waits)
```

In production, the code that owns the scheduler or command-line entry point can decide whether to actually sleep. The core retry decision remains testable because it returns the wait plan.

## ⚠️ Common Mistakes

- Retrying every exception, including validation and security errors.
- Retrying forever without a maximum attempt count.
- Sleeping inside tests and making the test suite slow.
- Retrying operations that are not idempotent.
- Hiding the final failure instead of logging the attempt count and reason.

## 💡 Reminder

Retries improve reliability only when the operation is safe to attempt again.

## 🧼 Clean-Code Lens

- Define custom exception types for retryable and non-retryable failures.
- Keep retry policy data separate from the operation being retried.
- Limit attempts and delays.
- Log each failed attempt with a safe reason and attempt number.
- Make side effects idempotent before adding retries.

## 🧪 Practice Tasks

1. Change `failures_before_success` to `3` and predict the wait list.
2. Change `max_attempts` to `2` and explain why the final error is raised.
3. Add a permanent error branch and confirm it is not retried.
4. Add a `job_name` field to `RetryPolicy` or the log context.
5. Write a sentence explaining why retries can hurt an API service.

## ✅ Knowledge Check

1. What is a transient failure?
2. Why should retry policies have a maximum attempt count?
3. Why should bad JSON usually not be retried?
4. What is backoff?
5. Why should retry tests avoid real sleeping?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: temporary condition, bounded attempts, same invalid input, increasing delay, fast deterministic tests
  WATCH: retrying is not a substitute for validation
END

PRACTICE
BEGIN
  CONSIDER: delays 0.1/0.5/1.0, final transient error, PermanentBackupError, log context
  WATCH: service load and duplicate side effects
END
```

## 🔗 Resources

- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Retry only failures that are likely to recover.
- Backoff makes repeated retries less aggressive.
- Retry logic should be bounded, logged, and testable.
