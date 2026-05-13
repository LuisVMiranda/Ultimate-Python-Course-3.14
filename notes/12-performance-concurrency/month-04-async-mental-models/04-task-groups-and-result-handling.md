# 04 - Task Groups and Result Handling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why grouped async tasks need ownership.
- Use `asyncio.TaskGroup` to run related tasks.
- Decide when a worker should catch expected failures and return a result.
- Summarize successes, failures, and timeouts without losing context.

## 🧠 Layman Explanation

Running several async tasks is like sending a small inspection team into a building. You need to know who went in, what each person checked, and what happened if one inspection failed. A task group gives the team an owner: when the group exits, the tasks are done or the failure is raised.

Sometimes you want one failed check to stop the whole group. Other times, such as a status dashboard, you want every check to return a clear result so the report can show partial failure.

> Mental model: a task group owns related tasks; your result design decides whether one failure stops the group or becomes part of the report.

## 🌍 Why This Matters

Professional async code should avoid orphan tasks. An orphan task is work that was started but no longer has a clear owner. Orphan tasks make shutdown, errors, logs, and tests harder to reason about.

`TaskGroup` helps express structured concurrency: tasks are started inside a block, and the block waits for them before continuing. This lesson wraps expected probe failures into `CheckResult` objects so a status report can show all outcomes.

## 📚 Concept Walkthrough

| Pattern | Use It When | Tradeoff |
|---|---|---|
| Direct `await` | One step depends on the previous step | Simple but not concurrent |
| `asyncio.gather()` | You want a compact result list | Easy, but ownership can be less explicit |
| `asyncio.TaskGroup` | Related tasks should have a clear lifetime | Requires collecting task results deliberately |
| Return error result | Failure is expected business information | Report continues |
| Let exception escape | Failure should stop the whole operation | Stronger fail-fast behavior |

## 💻 Code Example

```python
from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class CheckRequest:
    name: str
    delay_seconds: float
    expected_status: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    detail: str


async def read_status(request: CheckRequest) -> str:
    await asyncio.sleep(request.delay_seconds)
    if request.expected_status == "error":
        raise ValueError("simulated probe failure")
    return request.expected_status


async def check_one(request: CheckRequest, timeout_seconds: float) -> CheckResult:
    try:
        async with asyncio.timeout(timeout_seconds):
            status = await read_status(request)
    except TimeoutError:
        return CheckResult(request.name, "timeout", "probe exceeded timeout")
    except ValueError as exc:
        return CheckResult(request.name, "error", str(exc))

    if status == "ok":
        return CheckResult(request.name, "ok", "service is healthy")
    return CheckResult(request.name, "review", f"reported {status}")


async def run_grouped_checks(requests: list[CheckRequest], timeout_seconds: float) -> list[CheckResult]:
    tasks: list[asyncio.Task[CheckResult]] = []
    async with asyncio.TaskGroup() as group:
        for request in requests:
            task = group.create_task(check_one(request, timeout_seconds), name=f"check:{request.name}")
            tasks.append(task)
    return [task.result() for task in tasks]


def summarize(results: list[CheckResult]) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
    lines = ["Grouped async check summary"]
    for status, count in sorted(counts.items()):
        lines.append(f"- {status}: {count}")
    for result in sorted(results, key=lambda item: item.name):
        lines.append(f"{result.name}: {result.status} ({result.detail})")
    return "\n".join(lines)


async def main() -> None:
    requests = [
        CheckRequest("billing", 0.05, "ok"),
        CheckRequest("search", 0.20, "slow"),
        CheckRequest("support", 0.30, "ok"),
        CheckRequest("reports", 0.05, "error"),
    ]
    results = await run_grouped_checks(requests, timeout_seconds=0.15)
    print(summarize(results))


if __name__ == "__main__":
    asyncio.run(main())
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Starting tasks without a lifetime owner | Orphan work continues unexpectedly | Use structured blocks like `TaskGroup` |
| Letting expected failures crash a dashboard | One bad service hides all other statuses | Convert expected failures to result objects |
| Catching too broadly inside every worker | Real bugs become report noise | Catch only expected exceptions |
| Reading task results before group exit | Tasks may not be finished | Collect results after the group block |

## 💡 Reminder

Task groups make ownership clearer, but you still need a result strategy that fits the workflow.

## 🧼 Clean-Code Lens

- Keep request, worker, group runner, and formatter separate.
- Return typed result objects for expected operational outcomes.
- Use fail-fast exceptions for programmer errors or impossible states.
- Name tasks when debugging concurrent reports.
- Keep timeout behavior consistent across the group.

## 🧪 Practice Tasks

1. Add a `"degraded"` expected status and map it to `"review"`.
2. Add a field that records the timeout budget used for each result.
3. Change the summary to list review and timeout services first.
4. Explain when you would let an exception escape the `TaskGroup` instead of returning an error result.

## ✅ Knowledge Check

1. What ownership problem does `TaskGroup` help solve?
2. Why does this lesson catch `ValueError` inside `check_one()`?
3. When are task results read in the example?
4. What is the tradeoff between fail-fast and report-all behavior?
5. Why should expected operational failures include service names?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: degraded mapping, timeout metadata, report ordering, fail-fast judgment
  WATCH: do not hide unexpected programmer errors as normal status
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: structured lifetime, expected failure, after group exit, stop versus summarize, context
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: Task Groups](https://docs.python.org/3.14/library/asyncio-task.html#task-groups)
- [Python 3.14 Standard Library: Running Tasks Concurrently](https://docs.python.org/3.14/library/asyncio-task.html#running-tasks-concurrently)
- [Python 3.14 Standard Library: `ExceptionGroup`](https://docs.python.org/3.14/library/exceptions.html#ExceptionGroup)

## 🧭 Takeaways

- Grouped async tasks need clear ownership.
- `TaskGroup` makes related task lifetime explicit.
- Expected operational failures can be returned as reportable results.
- Result objects preserve context across concurrent work.

