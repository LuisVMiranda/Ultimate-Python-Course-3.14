# Bounded Queues, Retry Pacing, and Backoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why offline replay needs queue limits and retry delays.
- Use `collections.deque` for predictable first-in, first-out replay.
- Model retry attempts without busy waiting.
- Apply simple backoff rules in a deterministic example.

## 🧠 Layman Explanation

Retrying is like knocking on a locked door. Knocking once later is reasonable. Hammering the door nonstop wastes energy and annoys everyone nearby. A device should wait between attempts and eventually stop or report a problem.

> Key mental model: retry loops should be paced, bounded, and observable.

## 🌍 Why This Matters

Disconnected devices often run on small computers, batteries, or limited storage. A tight retry loop can burn CPU, fill logs, drain power, and make recovery harder. Professional retry behavior has limits.

| Retry decision | Why it matters |
|---|---|
| Maximum queue size | Prevents unlimited memory or disk growth |
| Maximum attempts | Prevents one bad record from blocking forever |
| Retry delay | Avoids busy waiting |
| Backoff | Gives a recovering network time to settle |
| Drop reason | Makes failure visible |

## 📚 Concept Walkthrough

A replay queue should answer four questions:

1. Which record is next?
2. How many times has it been attempted?
3. When is it eligible to retry?
4. What happens when it exceeds the retry limit?

This lesson uses a fake clock value instead of `time.sleep()` so tests can stay fast and deterministic.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Retrying all records immediately after every failed send.
- Using `while True` without a clear stop condition.
- Letting one permanently bad record block the rest of the queue forever.
- Forgetting to report dropped records.
- Sleeping inside tests instead of using fake time.

## 💡 Reminder

If retry behavior cannot be explained in a table, it is probably too vague for a device.

## 🧼 Clean-Code Lens

- Keep retry delay calculation in one small function.
- Pass `now_seconds` into testable code instead of calling real time everywhere.
- Treat queue overflow as an explicit error.
- Return a summary that can be reported or tested.

## 🧪 Practice Tasks

1. Change the backoff cap from `60` seconds to `30` seconds.
2. Add a record that has already reached the retry limit.
3. Add a `skipped` list for records not due yet.
4. Explain why fake time is better than `time.sleep()` in unit tests.

## ✅ Knowledge Check

1. Why does the example use `deque`?
2. What prevents the replay queue from growing without limit?
3. Why is `now_seconds` passed into the function?
4. What does backoff protect?
5. Why should dropped records be reported?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: FIFO replay, max_queue_size, fake clock, network recovery, observability
  WATCH: retrying forever
END

PRACTICE
BEGIN
  CONSIDER: min cap, attempts, not-due state, deterministic tests
  WATCH: hiding delays inside untestable sleep calls
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Retry loops need bounds, delays, and visible outcomes.
- Fake time keeps replay logic easy to test.
- Backoff is a reliability habit, not an advanced luxury.
