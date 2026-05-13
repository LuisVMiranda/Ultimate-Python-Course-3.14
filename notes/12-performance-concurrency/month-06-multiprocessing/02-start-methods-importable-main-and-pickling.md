# Start Methods, Importable Main, and Pickling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why multiprocessing scripts need an importable main module.
- Describe the major Python process start methods.
- Identify worker functions and arguments that can be pickled.
- Write a script that uses a chosen multiprocessing context safely.

## 🧠 Layman Explanation

A new process does not magically remember every private detail from the parent program. It often starts a fresh Python interpreter and imports your script so it can find the function you asked it to run. If your worker function is hidden inside another function, or if the script starts new processes while being imported, the child process can get lost or start repeating the parent setup.

> Key mental model: a process worker must be able to import the recipe and unpack the ingredients.

The "recipe" is the top-level function. The "ingredients" are the arguments. Pickle is the standard-library serialization system that many multiprocessing tools use to move those arguments and return values across process boundaries.

## 🌍 Why This Matters

Professional multiprocessing code must run on more than one developer machine. Windows uses the `spawn` start method. Modern Python 3.14 changed POSIX defaults away from `fork`, and code that accidentally depended on fork inheritance can break. Portable code should assume workers need importable functions and serializable data.

| Concern | Safe Habit | Why It Helps |
|---|---|---|
| Script import | Use `if __name__ == "__main__":` | Prevents child imports from rerunning orchestration. |
| Worker lookup | Define worker functions at module top level | Child processes can import them by name. |
| Data transfer | Use simple dataclasses, tuples, strings, ints | Pickle can serialize them predictably. |
| Platform behavior | Test from a real `.py` file | Interactive sessions are not reliable for process pools. |
| Start method | Use `get_context()` when needed | Makes process behavior explicit. |

## 📚 Concept Walkthrough

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Start method | How Python creates a child process. | `spawn`, `fork`, or `forkserver` depending on platform. |
| `spawn` | Start a fresh interpreter. | Default on Windows and macOS. |
| `forkserver` | Ask a server process to fork clean workers. | Default on many POSIX Python 3.14 builds. |
| `fork` | Copy the current process. | No longer the default in Python 3.14. |
| Picklable | Can be serialized and recreated. | Required for most worker inputs and results. |

## 💻 Code Example

This script validates fictional invoice review jobs. It explicitly requests the `spawn` context so the code models the stricter behavior learners will see on Windows.

```python
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context


@dataclass(frozen=True)
class ReviewJob:
    invoice_id: str
    cents: int
    approval_steps: tuple[str, ...]


def review_invoice(job: ReviewJob) -> tuple[str, str]:
    if job.cents < 0:
        return job.invoice_id, "invalid amount"
    if job.cents >= 100_000 and "manager" not in job.approval_steps:
        return job.invoice_id, "needs manager approval"
    return job.invoice_id, "ready"


def build_jobs() -> list[ReviewJob]:
    return [
        ReviewJob("INV-100", 12_500, ("clerk",)),
        ReviewJob("INV-101", 250_000, ("clerk", "manager")),
        ReviewJob("INV-102", 140_000, ("clerk",)),
    ]


def main() -> None:
    context = get_context("spawn")
    with ProcessPoolExecutor(max_workers=2, mp_context=context) as executor:
        results = list(executor.map(review_invoice, build_jobs()))

    for invoice_id, status in sorted(results):
        print(f"{invoice_id}: {status}")


if __name__ == "__main__":
    main()
```

The example avoids lambdas, nested functions, open file handles, database connections, and live service clients. Those objects either cannot be pickled or should not be copied into workers casually.

## ⚠️ Common Mistakes

- Running multiprocessing examples from a REPL and expecting the same behavior as a script.
- Passing a lambda or nested function to a process pool.
- Passing open files, locks, sockets, or database connections as worker arguments.
- Setting the global start method repeatedly.
- Assuming old `fork` behavior is portable or still the default.

## 💡 Reminder

If a child process cannot import the worker function and rebuild the argument from serialized data, the design is too hidden for a process pool.

## 🧼 Clean-Code Lens

- Keep worker functions pure when possible: input in, result out.
- Use dataclasses for structured worker inputs.
- Keep orchestration in `main()` and worker logic at module top level.
- Prefer `get_context()` over global start-method changes in reusable code.
- Document any platform-specific process assumption.

## 🧪 Practice Tasks

1. Add a new invoice job with a negative amount and predict its status.
2. Explain why `review_invoice()` is safe to send to a process pool.
3. Replace the tuple of approval steps with a list, then explain whether that is still picklable.
4. Write a short note explaining why an open database connection should not be passed to a worker.

## ✅ Knowledge Check

1. What does the `if __name__ == "__main__":` guard protect?
2. Why are top-level worker functions safer than nested functions?
3. What does pickling do for multiprocessing?
4. Why is relying on `fork` behavior risky in Python 3.14?
5. Why should reusable libraries avoid forcing one global start method?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: import safety, top-level names, serialization, start method changes
  WATCH: child process repeats imports under spawn-like behavior
END

PRACTICE
BEGIN
  CHANGE: fictional ReviewJob values
  EXPLAIN: picklable fields, no live resources, clear worker boundary
  AVOID: nested worker, lambda, open connection argument
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: multiprocessing contexts and start methods](https://docs.python.org/3.14/library/multiprocessing.html#contexts-and-start-methods)
- [Official Python 3.14 documentation: `pickle`](https://docs.python.org/3.14/library/pickle.html)
- [Official Python 3.14 documentation: `__main__`](https://docs.python.org/3.14/library/__main__.html)

## 🧭 Takeaways

- Portable process code assumes workers import your module and unpickle inputs.
- Python 3.14 no longer defaults to `fork` anywhere, so explicit process-safe design matters.
- Top-level functions, simple data, and a guarded `main()` are the foundation.

