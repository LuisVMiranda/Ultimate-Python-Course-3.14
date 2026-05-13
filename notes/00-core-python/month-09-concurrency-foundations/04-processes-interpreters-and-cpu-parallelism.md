# 04 - Processes, Interpreters, and CPU Parallelism

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why CPU-bound work often needs a different model than I/O-bound work.
- Use `ProcessPoolExecutor` for independent CPU-heavy tasks.
- Describe Python 3.14 process start-method changes.
- Explain what `InterpreterPoolExecutor` adds in Python 3.14.
- Recognize pickling, isolation, and startup-cost constraints.

## 🧠 Layman Explanation

Threads are workers in the same room. Processes are separate rooms with separate notebooks. Subinterpreters are more like separate workbenches inside one building: they are isolated from each other, but Python 3.14 gives you higher-level tools to run work in them.

Separate rooms reduce accidental interference, but moving information between rooms takes packaging and delivery.

> Mental model: CPU parallelism is easier to reason about when each worker gets its own input and returns its own result.

## 🌍 Why This Matters

Many professional Python jobs include CPU-heavy work:

- Parsing large logs.
- Compressing or transforming data.
- Scoring many documents.
- Running independent calculations.
- Preparing reports.

For these tasks, threads may not help much in the normal CPython build because only one thread executes Python bytecode at a time under the Global Interpreter Lock. Processes and Python 3.14 interpreter pools can provide true multi-core parallelism, but they require stricter data boundaries.

## 📚 Concept Walkthrough

| Tool | Memory Model | Best Fit | Main Constraint |
|---|---|---|---|
| `ThreadPoolExecutor` | Shared memory | Blocking I/O | Race conditions |
| `ProcessPoolExecutor` | Separate processes | CPU-heavy pure functions | Picklable functions and data |
| `InterpreterPoolExecutor` | Isolated interpreters in worker threads | CPU-heavy isolated tasks in Python 3.14 | Pickling and interpreter isolation |
| Free-threaded Python build | Threads can run without the GIL | Thread-aware programs and compatible packages | Build choice and extension readiness |

## 💻 Process Pool Example

This example scores small document snippets. The worker function is top-level so it can be imported by child processes.

```python
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DocumentJob:
    name: str
    text: str


@dataclass(frozen=True, slots=True)
class DocumentScore:
    name: str
    keyword_hits: int


KEYWORDS = ("error", "failed", "timeout", "retry")


def score_document(job: DocumentJob) -> DocumentScore:
    lowered = job.text.lower()
    hits = sum(lowered.count(keyword) for keyword in KEYWORDS)
    return DocumentScore(name=job.name, keyword_hits=hits)


def score_documents(
    jobs: list[DocumentJob],
    max_workers: int,
) -> list[DocumentScore]:
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1")

    scores: list[DocumentScore] = []
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        future_to_name = {
            executor.submit(score_document, job): job.name
            for job in jobs
        }

        for future in as_completed(future_to_name):
            scores.append(future.result())

    return sorted(scores, key=lambda score: score.name)
```

When this code lives in a real script, call it from a main guard:

```python
def main() -> None:
    jobs = [
        DocumentJob("api.log", "timeout then retry then success"),
        DocumentJob("worker.log", "failed job and retry"),
    ]
    for score in score_documents(jobs, max_workers=2):
        print(f"{score.name}: {score.keyword_hits}")


if __name__ == "__main__":
    main()
```

The main guard is especially important on Windows and with process start methods that import the main module.

## 🧭 Python 3.14 Process Start-Method Change

Python 3.14 changed the default process start method away from `fork`. On POSIX platforms, `forkserver` became the default. Code that depends on `fork` must request it explicitly, but beginner course code should usually avoid depending on `fork` behavior.

Practical consequences:

- Put process-pool startup behind `if __name__ == "__main__":`.
- Use top-level functions, not lambdas or nested functions, for submitted work.
- Pass picklable data.
- Avoid relying on child processes seeing changed global state.
- Let libraries accept a multiprocessing context instead of forcing one silently.

## 💻 Interpreter Pool Example

Python 3.14 adds `InterpreterPoolExecutor`, which runs tasks in isolated interpreters through the familiar futures interface.

```python
from concurrent.futures import InterpreterPoolExecutor


def count_words(text: str) -> int:
    return len(text.split())


def count_many_documents(texts: list[str]) -> list[int]:
    with InterpreterPoolExecutor(max_workers=2) as executor:
        return list(executor.map(count_words, texts))
```

This can provide true multi-core parallelism because each worker interpreter has its own Global Interpreter Lock. The tradeoff is isolation: mutable objects are not shared between interpreters, and callables, arguments, and return values are serialized.

## 🧪 When Not to Use a Process or Interpreter Pool

| Situation | Better Starting Point |
|---|---|
| Only five tiny calculations | Plain loop |
| Work mostly waits on network | Threads or async I/O |
| Function needs a live database connection object | Open resources inside worker or redesign |
| Data is huge and expensive to serialize | Stream, batch carefully, or use domain tools |
| Worker mutates shared application state | Return results and merge in main process |

## ⚠️ Common Mistakes

- Submitting lambdas or nested functions to a process pool.
- Forgetting the main guard in scripts that start processes.
- Passing open file handles, database connections, or locks as task arguments.
- Sending huge data to workers without measuring serialization cost.
- Calling future or executor methods from inside a process-pool worker.
- Assuming `InterpreterPoolExecutor` shares mutable objects like threads do.
- Treating free-threaded Python as a reason to ignore synchronization.

## 💡 Reminder

CPU parallelism works best when each worker receives plain data, performs a pure calculation, and returns plain data.

## 🧼 Clean-Code Lens

- Keep worker functions top-level.
- Keep worker inputs and outputs small and explicit.
- Use dataclasses for structured picklable data.
- Keep external resources out of submitted arguments.
- Sort results when presentation order matters.
- Measure before adding parallelism.
- Document which executor model a function expects.

## 🧪 Practice Tasks

1. Write a top-level function that scores one text for keyword hits.
2. Run the function over five documents with `ProcessPoolExecutor`.
3. Add a main guard around the script entry point.
4. Replace the process pool with `InterpreterPoolExecutor` and note what code stayed the same.
5. Write a paragraph explaining why an open file object should not be submitted as worker input.

## ✅ Knowledge Check

1. Why are processes often useful for CPU-bound Python work?
2. Why must process-pool worker functions usually be top-level?
3. What changed about process start methods in Python 3.14?
4. What is the key isolation tradeoff of `InterpreterPoolExecutor`?
5. Why can serialization cost erase a parallel speedup?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: top-level function, plain text input, int count output
END

TASK 2
BEGIN
  CONSIDER: ProcessPoolExecutor, submit or map, collect results
END

TASK 3
BEGIN
  CONSIDER: if __name__ == "__main__", main function, process startup
END

TASK 4
BEGIN
  CONSIDER: InterpreterPoolExecutor, same futures interface, isolated workers
END

TASK 5
BEGIN
  CONSIDER: pickling, resource ownership, child process boundaries
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: separate interpreters or processes, importable function, forkserver or non-fork default, isolated mutable state, data transfer overhead
END
```

## 🔗 Resources

- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `ProcessPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#processpoolexecutor)
- [Python 3.14 `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Python 3.14 `concurrent.interpreters` documentation](https://docs.python.org/3.14/library/concurrent.interpreters.html)
- [Python 3.14 `multiprocessing` documentation](https://docs.python.org/3.14/library/multiprocessing.html)
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html)

## 🧭 Takeaways

- Threads are often for I/O; processes and interpreters are often for CPU-heavy work.
- Python 3.14 makes interpreter pools a first-class standard-library option.
- Process-pool code needs importable worker functions and picklable data.
- The Python 3.14 process start-method change rewards portable process habits.
- Parallelism is useful only when the work is large enough to justify coordination cost.

