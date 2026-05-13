# ProcessPoolExecutor Basics

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `ProcessPoolExecutor` for a small CPU-worker pool.
- Choose between `map()`, `submit()`, and `as_completed()`.
- Collect worker exceptions without hiding failed jobs.
- Shut down a process pool with a context manager.

## 🧠 Layman Explanation

A process pool is like hiring a fixed number of temporary workers. You hand out job cards, each worker completes one card at a time, and the manager collects the results. If one card has bad instructions, you want to know which card failed instead of pretending the whole batch succeeded.

> Key mental model: a pool owns worker processes; futures are receipts for submitted work.

`ProcessPoolExecutor` gives you a higher-level interface than managing individual `multiprocessing.Process` objects. It still uses multiprocessing underneath, so the same import and pickling rules apply.

## 🌍 Why This Matters

Many production scripts need controlled parallelism: score records, transform files, validate generated artifacts, or run CPU-heavy checks. A pool lets you limit how many workers run at once. Futures let you connect each result or exception back to the job that produced it.

| API | Best For | Watch Out |
|---|---|---|
| `executor.map()` | Same function over many inputs, ordered output | Exceptions appear when you read the result. |
| `executor.submit()` | Individual jobs with metadata | You must track futures yourself. |
| `as_completed()` | Handling results as jobs finish | Output order is completion order, not input order. |
| Context manager | Clean shutdown | Leaving pools open can leak resources. |

## 📚 Concept Walkthrough

| Term | Meaning | Practical Use |
|---|---|---|
| Executor | Object that owns worker resources. | Creates and shuts down the process pool. |
| Future | Placeholder for a result that may arrive later. | Ask for `.result()` and handle exceptions. |
| Timeout | Maximum time you are willing to wait. | Prevents scripts from hanging forever. |
| Worker exception | Error raised inside the process. | Must be reported with job context. |

## 💻 Code Example

This example scores fictional document checks. One document is intentionally invalid so the parent process can report the failure clearly.

```python
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentJob:
    document_id: str
    page_count: int
    words_per_page: int


def estimate_review_cost(job: DocumentJob) -> tuple[str, int]:
    if job.page_count <= 0:
        raise ValueError(f"{job.document_id} has no pages")
    if job.words_per_page <= 0:
        raise ValueError(f"{job.document_id} has invalid word density")

    score = 0
    for page in range(job.page_count):
        score += (page + 1) * job.words_per_page
    return job.document_id, score


def build_jobs() -> list[DocumentJob]:
    return [
        DocumentJob("DOC-001", 8, 320),
        DocumentJob("DOC-002", 0, 280),
        DocumentJob("DOC-003", 5, 410),
    ]


def main() -> None:
    jobs = build_jobs()
    with ProcessPoolExecutor(max_workers=2) as executor:
        future_to_job = {
            executor.submit(estimate_review_cost, job): job for job in jobs
        }

        for future in as_completed(future_to_job):
            job = future_to_job[future]
            try:
                document_id, score = future.result(timeout=2)
            except ValueError as error:
                print(f"{job.document_id}: rejected: {error}")
            else:
                print(f"{document_id}: estimated cost score {score}")


if __name__ == "__main__":
    main()
```

In real scripts, catching `Exception` broadly may be useful at a reporting boundary, but beginners should first learn to catch expected errors precisely and let unexpected programming bugs stay visible.

## ⚠️ Common Mistakes

- Calling `.result()` without remembering which job created the future.
- Swallowing worker exceptions and printing only "failed."
- Submitting work from inside a worker process to the same pool.
- Assuming `as_completed()` returns results in the original order.
- Forgetting that timeout does not automatically stop already-running CPU work.

## 💡 Reminder

Every result should still be traceable to the job that produced it.

## 🧼 Clean-Code Lens

- Create a `future_to_job` mapping when job context matters.
- Catch expected worker exceptions near result collection.
- Use context managers to shut down executors.
- Keep worker functions independent from the executor.
- Keep timeouts realistic and document what happens after timeout.

## 🧪 Practice Tasks

1. Add a document with `words_per_page` set to `0` and predict the report.
2. Replace `as_completed()` with `executor.map()` and explain what changes about output order.
3. Add a `category` field to `DocumentJob` and include it in error messages.
4. Explain why a worker should not call methods on the same executor.

## ✅ Knowledge Check

1. What does a `Future` represent?
2. Why is a `future_to_job` mapping useful?
3. How does `as_completed()` order results?
4. Where do worker exceptions appear in the parent process?
5. Why does the executor context manager matter?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: future receipt, job context, completion order, result boundary
  WATCH: timeout is not the same as safe cancellation
END

PRACTICE
BEGIN
  CHANGE: fictional DocumentJob records
  COMPARE: map ordered output vs as_completed finish order
  REPORT: document id, category, expected validation failure
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `ProcessPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#processpoolexecutor)
- [Official Python 3.14 documentation: `Future` objects](https://docs.python.org/3.14/library/concurrent.futures.html#future-objects)
- [Official Python 3.14 documentation: `as_completed()`](https://docs.python.org/3.14/library/concurrent.futures.html#concurrent.futures.as_completed)

## 🧭 Takeaways

- `ProcessPoolExecutor` is the usual high-level interface for process pools.
- Futures let you connect results and errors back to submitted work.
- Clean shutdown and explicit error reporting are part of correctness, not polish.

