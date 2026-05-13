# 03 - Worker Threads and Safe Message Queues

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a worker thread can help with slow local work.
- Use `queue.Queue` to pass messages safely between threads.
- Avoid touching Tkinter widgets from worker code.
- Design simple progress, error, and done messages.
- Recognize race-condition risks in shared mutable state.

## 🧠 Layman Explanation

A worker thread is like sending a helper to the back room while the front desk keeps serving users. The helper can do slow work, but they should not rearrange the front desk directly. Instead, they leave messages in a safe inbox.

In Python, `queue.Queue` is that inbox. The worker puts messages into the queue. The GUI checks the queue from the main Tkinter thread and updates widgets there.

> Mental model: workers do work; the UI thread updates the UI.

## 🌍 Why This Matters

Desktop apps often need to read many local files, generate reports, or perform slow calculations. A worker thread can keep the window responsive, but it introduces coordination risk. If worker code and UI code both mutate the same data directly, bugs become timing-dependent and hard to reproduce.

A queue keeps the boundary simple: messages cross the thread boundary; widgets do not.

## 📚 Concept Walkthrough

| Concept | Meaning | Safe Habit |
|---|---|---|
| Worker thread | Background path of execution | Run slow work away from the UI callback |
| Message queue | Thread-safe communication inbox | Send progress records to the UI |
| Race condition | Bug caused by timing between operations | Avoid shared mutable state |
| Sentinel message | Special message meaning work is finished | Send `done` explicitly |
| Exception message | Error converted to a report | Show useful failure without crashing silently |

## 💻 Code Example: Worker Messages

This example runs in the terminal and does not open a window. A later lesson will connect the same pattern to Tkinter.

```python
from dataclasses import dataclass
from queue import Empty, Queue
from threading import Thread
from time import sleep


@dataclass(frozen=True)
class TaskMessage:
    kind: str
    detail: str
    completed: int
    total: int


def clean_record(record: str) -> str:
    name = record.strip()
    if not name:
        raise ValueError("Record name cannot be blank.")
    return name.casefold().replace(" ", "-")


def worker(records: list[str], messages: Queue[TaskMessage]) -> None:
    total = len(records)
    completed = 0
    try:
        for record in records:
            cleaned = clean_record(record)
            completed += 1
            messages.put(TaskMessage("progress", cleaned, completed, total))
            sleep(0.01)
        messages.put(TaskMessage("done", "Batch complete.", completed, total))
    except Exception as exc:
        messages.put(TaskMessage("error", str(exc), completed, total))


def drain_messages(messages: Queue[TaskMessage]) -> list[TaskMessage]:
    drained: list[TaskMessage] = []
    while True:
        try:
            drained.append(messages.get_nowait())
        except Empty:
            return drained


def demo() -> None:
    messages: Queue[TaskMessage] = Queue()
    records = [" Quarterly Report ", " Inventory Snapshot ", " Support Queue "]
    thread = Thread(target=worker, args=(records, messages), daemon=False)
    thread.start()
    thread.join(timeout=2)

    for message in drain_messages(messages):
        print(f"{message.kind}: {message.detail} ({message.completed}/{message.total})")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Worker directly changes labels | Tkinter calls happen from the wrong thread | Send a queue message |
| Sharing one mutable list everywhere | Timing bugs and half-written state | Treat messages as immutable records |
| Swallowing worker exceptions | App looks stuck | Send an `error` message |
| Forgetting a done message | UI never knows work ended | Send an explicit sentinel |
| Using daemon threads casually | Work can be cut off at exit | Choose shutdown behavior deliberately |

## 💡 Reminder

Threads make responsiveness possible, but they also make boundaries more important.

## 🧼 Clean-Code Lens

- Use small immutable message records.
- Keep worker functions independent from Tkinter.
- Convert exceptions into user-safe error messages.
- Keep queue draining on the UI side.
- Avoid shared mutable state unless there is a clear lock or ownership rule.

## 🧪 Practice Tasks

1. Add a `skipped` message kind for records that are comments.
2. Add a `started` message before the first record.
3. Make `clean_record()` reject names longer than 40 characters.
4. Write a short explanation of why `Queue.get_nowait()` is useful for UI polling.
5. Add a unit test for the blank-record error path.

## ✅ Knowledge Check

1. Why should worker code avoid direct widget updates?
2. What does `queue.Queue` provide in this pattern?
3. Why is an explicit `done` message useful?
4. What is a race condition?
5. Why might daemon threads be risky for unfinished work?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: startswith("#"), TaskMessage kind, completed count policy
END

TASK 2
BEGIN
  CONSIDER: messages.put before loop, total count
END

TASK 3
BEGIN
  CONSIDER: len after strip, ValueError, tests
END

TASK 4
BEGIN
  CONSIDER: polling without blocking event loop
END

TASK 5
BEGIN
  CONSIDER: assertRaises, clean_record, blank string
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: UI thread, thread-safe inbox, sentinel, timing bug, graceful shutdown
END
```

## 🔗 Resources

- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)

## 🧭 Takeaways

- A worker thread can keep the UI thread free.
- Tkinter widget updates belong on the Tkinter thread.
- `queue.Queue` is a practical communication boundary.
- Progress, errors, and completion should be explicit messages.
- Shared mutable state is where many thread bugs begin.
