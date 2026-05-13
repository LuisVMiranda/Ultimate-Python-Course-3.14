# Starting, Joining, and Naming Worker Threads

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Start a small `threading.Thread` worker.
- Pass arguments into a worker without hidden global data.
- Use `join()` so the main program waits for worker completion.
- Name threads to make logs easier to read.
- Explain why direct thread management is useful to understand even when thread pools are often cleaner.

## 🧠 Layman Explanation

Starting a thread is like asking a coworker to handle one task while you keep organizing the desk. Joining the thread is like waiting at the end and saying, "Before I submit the final report, I need to know your task finished."

> Key mental model: start begins worker activity, join makes the main path wait for a worker to finish.

Without `join()`, the main code may read results too early or end before cleanup is clear. Python will wait for regular non-daemon threads before the process exits, but professional code should still show where completion is expected.

## 🌍 Why This Matters

Direct threads show up in desktop tools, small background monitors, embedded-style scripts, and teaching code. Even when `ThreadPoolExecutor` is the better production choice, understanding `Thread`, arguments, names, and joins makes higher-level thread pools less mysterious.

Thread names also matter in logs. If a support tool writes `asset-worker-2 failed validation`, that is more useful than an unnamed background error.

## 📚 Concept Walkthrough

| Thread lifecycle idea | Plain meaning | Professional habit |
|---|---|---|
| Create | Build the worker object | Provide a clear target function |
| Start | Let the worker run | Start only after arguments are ready |
| Work | Target function executes | Keep side effects narrow |
| Join | Wait for completion | Join before final reporting |
| Name | Human-readable worker label | Make logs and failures traceable |

## 💻 Code Example

This example validates fictional asset names in separate threads. It uses a lock only for the shared log list, keeping each worker's calculation separate.

```python
from __future__ import annotations

from threading import Lock, Thread, current_thread
from time import sleep


def validate_asset(asset_name: str, log: list[str], log_lock: Lock) -> None:
    """Pretend to validate a local asset name."""
    sleep(0.03)
    is_valid = asset_name.endswith(".txt") and "/" not in asset_name and "\\" not in asset_name
    status = "valid" if is_valid else "needs review"

    with log_lock:
        log.append(f"{current_thread().name}: {asset_name} -> {status}")


def validate_assets(asset_names: list[str]) -> list[str]:
    log: list[str] = []
    log_lock = Lock()
    threads: list[Thread] = []

    for index, asset_name in enumerate(asset_names, start=1):
        thread = Thread(
            target=validate_asset,
            name=f"asset-worker-{index}",
            args=(asset_name, log, log_lock),
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return sorted(log)


def main() -> None:
    assets = ["intro.txt", "summary.txt", "../private.txt", "diagram.png"]
    for line in validate_assets(assets):
        print(line)


if __name__ == "__main__":
    main()
```

The worker receives everything it needs as arguments. That makes the shared boundary visible: only the `log` list needs coordination, and the lock protects the append step.

## ⚠️ Common Mistakes

- Calling the worker function directly instead of passing it as the thread target.
- Forgetting to call `start()`, then wondering why no worker ran.
- Reading shared results before calling `join()`.
- Using anonymous threads and then struggling to understand logs.
- Letting many manual threads grow without a clear limit.

## 💡 Reminder

When you manage threads directly, make the lifecycle obvious: create, start, join, then report.

## 🧼 Clean-Code Lens

- Name thread target functions after the work they perform.
- Keep worker arguments explicit.
- Store thread objects in a list so every worker can be joined.
- Protect shared output with a lock or move to a safer pattern such as a queue in later designs.
- Prefer a thread pool when you have many similar short tasks.

## 🧪 Practice Tasks

1. Add another fictional asset and predict whether it will be valid.
2. Remove the second join loop temporarily and explain why final reporting becomes unreliable.
3. Change the thread name prefix and observe how the log changes.
4. Move the asset validation rule into a separate function that returns a status string.

## ✅ Knowledge Check

1. What does `start()` do?
2. What does `join()` protect the main program from doing too early?
3. Why is a named thread helpful in logs?
4. Which object is shared by workers in the example?
5. Why is the validation rule itself easier to test than the full threaded workflow?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: worker begins, target function, separate path
END

CHECK 2
BEGIN
  CONSIDER: incomplete result, final report, cleanup moment
END

CHECK 3
BEGIN
  CONSIDER: traceability, worker identity, failure logs
END

CHECK 4
BEGIN
  CONSIDER: log list, lock, append boundary
END

CHECK 5
BEGIN
  CONSIDER: pure decision, input, expected status
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `threading.Thread`](https://docs.python.org/3.14/library/threading.html#thread-objects)
- [Official Python 3.14 documentation: lock objects](https://docs.python.org/3.14/library/threading.html#lock-objects)
- [Official Python 3.14 documentation: `time.sleep`](https://docs.python.org/3.14/library/time.html#time.sleep)

## 🧭 Takeaways

- `start()` begins worker execution; `join()` waits for completion.
- Thread names turn confusing background work into traceable logs.
- Shared output should be small, intentional, and protected.

