# InterpreterPoolExecutor Basics

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use the executor mental model with interpreter workers.
- Explain the main requirements for worker functions and arguments.
- Collect structured results without shared mutable state.
- Add a fallback executor for environments without Python 3.14 support.

## 🧠 Layman Explanation

An executor is a dispatch desk. You give it tasks, workers do the tasks, and you collect tickets when the work is done. `InterpreterPoolExecutor` uses workers in isolated Python rooms instead of ordinary shared-room threads.

The desk still feels familiar because it follows the `concurrent.futures` interface: submit work, wait for results, handle exceptions, and shut the executor down.

> Key mental model: the executor API is familiar; the worker boundary is stricter.

## 🌍 Why This Matters

`InterpreterPoolExecutor` is new in Python 3.14. It gives learners a way to experiment with subinterpreters without manually creating interpreters, starting threads, and sending messages. It also makes the professional tradeoff visible: the easier executor interface does not remove the need for importable functions, copyable data, explicit results, and measured performance.

| Executor Habit | Why It Matters |
|---|---|
| Use a `with` block | Ensures the executor shuts down. |
| Keep workers top-level | Supports serialization and importability. |
| Return plain shareable values | Avoids shared mutable state and unsupported return objects. |
| Catch result-time exceptions | Worker failures appear when futures are resolved. |
| Provide fallback for lessons | Lets learners still run the example shape. |

## 📚 Concept Walkthrough

| Part | Meaning | Practical Use |
|---|---|---|
| `submit()` | Schedule one callable. | Fine-grained task control. |
| `map()` | Schedule many similar calls. | Batch transformations. |
| `Future` | Handle for work that may finish later. | Results, exceptions, and cancellation checks. |
| Worker initializer | Optional setup inside each worker. | Use carefully; failures can break the pool. |
| Shareable result | A result made from simple supported values. | Crosses interpreter boundaries more reliably. |

## 💻 Code Example

This example uses `InterpreterPoolExecutor` when available and `ThreadPoolExecutor` as a teaching fallback. The fallback does not provide subinterpreter isolation; it only lets the script run on older machines.

```python
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256


DigestResult = tuple[str, str, int]


def repeated_digest(label_and_text: tuple[str, str], rounds: int = 2_000) -> DigestResult:
    label, text = label_and_text
    payload = text.encode("utf-8")
    for _ in range(rounds):
        payload = sha256(payload).digest()
    return label, payload.hex()[:12], rounds


def get_executor_class() -> tuple[type[ThreadPoolExecutor], str]:
    try:
        from concurrent.futures import InterpreterPoolExecutor
    except ImportError:
        return ThreadPoolExecutor, "ThreadPoolExecutor fallback"
    return InterpreterPoolExecutor, "InterpreterPoolExecutor"


def run_digest_jobs(items: tuple[tuple[str, str], ...]) -> list[DigestResult]:
    executor_class, executor_name = get_executor_class()
    print(f"Using {executor_name}")
    with executor_class(max_workers=2) as executor:
        return list(executor.map(repeated_digest, items))


def main() -> None:
    items = (
        ("billing", "refund queue audit"),
        ("support", "priority message review"),
        ("search", "index freshness check"),
    )
    for result in run_digest_jobs(items):
        label, digest_prefix, rounds = result
        print({"label": label, "digest_prefix": digest_prefix, "rounds": rounds})


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Defining the worker as a nested function or lambda and expecting every executor to handle it.
- Passing custom mutable objects when a small tuple would work.
- Ignoring exceptions until users report missing output.
- Measuring only startup overhead and dismissing the tool completely.
- Forgetting that the thread fallback is for teaching compatibility, not equivalent behavior.

## 💡 Reminder

If a worker cannot be tested as a normal top-level function, it is not ready for an interpreter pool.

## 🧼 Clean-Code Lens

- Keep the worker function importable and independent.
- Use plain shareable result values at interpreter boundaries.
- Keep executor selection in one helper.
- Use a context manager for shutdown.
- State clearly when fallback behavior is not the same as interpreter isolation.

## 🧪 Practice Tasks

1. Add a `rounds` argument to `run_digest_jobs()` and validate it is positive.
2. Add one item with empty text and decide whether to reject it or hash it.
3. Return the executor name alongside the results for reporting.
4. Wrap result collection in a small function that could log failures later.
5. Compare why this worker is easier to move than a worker that writes files directly.

## ✅ Knowledge Check

1. Why does this lesson use a top-level worker function?
2. What does the fallback executor provide, and what does it not provide?
3. Why is a context manager useful around an executor?
4. When do worker exceptions usually become visible?
5. Why are small tuples reasonable worker inputs and outputs here?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: importable worker, compatibility fallback, shutdown, future result, simple shareable message
  WATCH: fallback does not equal subinterpreter isolation
END

PRACTICE
BEGIN
  VALIDATE: rounds and text policy
  REPORT: executor name
  SEPARATE: worker calculation from file writing
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Official Python 3.14 documentation: `Executor.map()`](https://docs.python.org/3.14/library/concurrent.futures.html#concurrent.futures.Executor.map)
- [Official Python 3.14 documentation: `Future` objects](https://docs.python.org/3.14/library/concurrent.futures.html#future-objects)
- [Official Python 3.14 documentation: `hashlib`](https://docs.python.org/3.14/library/hashlib.html)

## 🧭 Takeaways

- `InterpreterPoolExecutor` uses a familiar futures API with stricter worker boundaries.
- Top-level functions and simple shareable data make executor work more portable.
- Fallbacks help course examples run, but they must be explained honestly.
- Result collection is where worker failures and design mistakes often surface.
