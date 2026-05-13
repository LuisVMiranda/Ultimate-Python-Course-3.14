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