# Timeouts, Cancellation, and Stop Signals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why threads need cooperative stopping.
- Use `threading.Event` as a shared stop signal.
- Apply timeouts when waiting for future results.
- Distinguish cancelling pending work from stopping already running work.
- Design worker loops that can exit cleanly.

## 🧠 Layman Explanation

Stopping a thread is not like unplugging a machine. It is more like raising a flag that says, "Please stop at the next safe checkpoint." The worker must look for the flag and choose a clean place to exit.

> Key mental model: Python gives threads ways to cooperate; it does not give you a safe general-purpose button that kills a running thread at any random line.

A timeout protects the caller from waiting forever. A stop signal helps workers finish early without corrupting shared state.

## 🌍 Why This Matters

Professional scripts need exit paths. A downloader should stop when the user cancels. A file processor should stop scheduling more work when too many items fail. A service checker should avoid hanging forever on one slow dependency.

Timeouts and stop signals also help tests. A deterministic test can prove that the worker exits when asked instead of sleeping forever.

## 📚 Concept Walkthrough

| Idea | Plain meaning | Practical use |
|---|---|---|
| Timeout | Maximum time to wait | Avoid stuck result collection |
| Stop event | Shared flag workers can check | Cooperative cancellation |
| Pending future | Scheduled but not running yet | May be cancelled before execution |
| Running future | Worker already started | Must cooperate to stop safely |
| Safe checkpoint | Place where exiting will not corrupt state | Between chunks, before next item |

## 💻 Code Example

This example simulates chunked downloads. Workers check the stop event between chunks.

```python
from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor, TimeoutError
from threading import Event
from time import sleep


def download_in_chunks(name: str, chunk_count: int, stop_event: Event) -> str:
    downloaded = 0
    for _ in range(chunk_count):
        if stop_event.is_set():
            return f"{name}: stopped after {downloaded} chunks"
        sleep(0.02)
        downloaded += 1
    return f"{name}: complete with {downloaded} chunks"


def collect_with_timeout() -> list[str]:
    stop_event = Event()
    results: list[str] = []

    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="chunk") as pool:
        futures: list[Future[str]] = [
            pool.submit(download_in_chunks, "guide-a", 2, stop_event),
            pool.submit(download_in_chunks, "guide-b", 10, stop_event),
        ]

        for future in futures:
            try:
                results.append(future.result(timeout=0.08))
            except TimeoutError:
                stop_event.set()
                results.append("timeout: requested workers to stop")

    return results


def main() -> None:
    for line in collect_with_timeout():
        print(line)


if __name__ == "__main__":
    main()
```

The timeout happens in the collector. The stop event is how running workers learn they should exit. A pending future may be cancellable, but a running worker needs cooperation.

## ⚠️ Common Mistakes

- Assuming a timeout automatically kills running worker code.
- Forgetting to check the stop event inside long loops.
- Checking the stop event only after all slow work is already done.
- Swallowing timeout problems without reporting which item was slow.
- Holding a lock while waiting on a future result.

## 💡 Reminder

Design the stop path before you need it. Threaded code without a clean stop path becomes hard to test and hard to trust.

## 🧼 Clean-Code Lens

- Put stop checks at safe checkpoints.
- Keep result waiting outside locks.
- Treat timeout values as configuration, not magic numbers scattered through code.
- Report timeout events without exposing private payloads.
- Keep cleanup paths idempotent so retrying or stopping twice is harmless.

## 🧪 Practice Tasks

1. Change the timeout and observe which fake download completes.
2. Add a third download and decide whether the worker count should change.
3. Add a reason string to the timeout result without exposing internal data.
4. Explain why the worker returns a status instead of raising an error when stopped.

## ✅ Knowledge Check

1. What does a `threading.Event` provide in this lesson?
2. Why does a timeout not automatically stop already running code?
3. Where should a worker check the stop signal?
4. Why should code avoid holding a lock while waiting for `future.result()`?
5. What is the difference between pending work and running work?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: shared flag, cooperative stop, thread-safe signal
END

CHECK 2
BEGIN
  CONSIDER: caller wait limit, worker still executing, cooperation
END

CHECK 3
BEGIN
  CONSIDER: chunk boundary, safe checkpoint, before next item
END

CHECK 4
BEGIN
  CONSIDER: deadlock risk, blocked workers, lock ownership
END

CHECK 5
BEGIN
  CONSIDER: not started, already started, cancel possibility
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: event objects](https://docs.python.org/3.14/library/threading.html#event-objects)
- [Official Python 3.14 documentation: future objects](https://docs.python.org/3.14/library/concurrent.futures.html#future-objects)
- [Official Python 3.14 documentation: `concurrent.futures.TimeoutError`](https://docs.python.org/3.14/library/concurrent.futures.html#concurrent.futures.TimeoutError)

## 🧭 Takeaways

- Threads should stop cooperatively at safe checkpoints.
- Timeouts protect the caller from waiting forever.
- Running work needs a stop signal; pending work may be cancellable.

