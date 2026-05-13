from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class PendingRecord:
    idempotency_key: str
    payload: str
    attempts: int = 0
    retry_after_seconds: int = 0


@dataclass
class ReplaySummary:
    sent: list[str]
    waiting: list[str]
    dropped: list[str]


class FakeSender:
    def __init__(self, failures_before_success: int) -> None:
        self.failures_before_success = failures_before_success

    def send(self, record: PendingRecord) -> bool:
        if self.failures_before_success > 0:
            self.failures_before_success -= 1
            return False
        return True


def next_delay_seconds(attempts: int) -> int:
    return min(60, 2 ** attempts)


def replay_due_records(
    records: list[PendingRecord],
    sender: FakeSender,
    *,
    now_seconds: int,
    max_queue_size: int,
    max_attempts: int,
) -> ReplaySummary:
    if len(records) > max_queue_size:
        raise OverflowError("replay queue exceeds safe size")

    queue: deque[PendingRecord] = deque(records)
    sent: list[str] = []
    waiting: list[str] = []
    dropped: list[str] = []

    while queue:
        record = queue.popleft()
        if record.retry_after_seconds > now_seconds:
            waiting.append(record.idempotency_key)
            continue

        if sender.send(record):
            sent.append(record.idempotency_key)
            continue

        attempts = record.attempts + 1
        if attempts >= max_attempts:
            dropped.append(record.idempotency_key)
            continue

        delay = next_delay_seconds(attempts)
        waiting.append(f"{record.idempotency_key}:retry-after-{now_seconds + delay}")

    return ReplaySummary(sent, waiting, dropped)


def demo() -> None:
    records = [
        PendingRecord("demo-001", '{"value": 22.1}'),
        PendingRecord("demo-002", '{"value": 22.3}', attempts=1, retry_after_seconds=30),
    ]
    summary = replay_due_records(
        records,
        FakeSender(failures_before_success=1),
        now_seconds=10,
        max_queue_size=5,
        max_attempts=3,
    )
    print(summary)


if __name__ == "__main__":
    demo()
