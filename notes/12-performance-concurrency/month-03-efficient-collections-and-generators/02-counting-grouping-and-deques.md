# 02 - Counting, Grouping, and Deques

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `Counter` to count labels clearly.
- Use `defaultdict` for simple grouping.
- Use `deque` for queue-like workflows.
- Explain the tradeoff between specialized collections and plain code.

## 🧠 Layman Explanation

Some containers come with a job title. A `Counter` is a tally sheet. A `defaultdict(list)` is a set of labeled folders that creates a folder when needed. A `deque` is a line where people can enter or leave efficiently from either end.

> Mental model: specialized collections are useful when their name matches the job.

## 🌍 Why This Matters

Counting, grouping, and queues appear in logs, dashboards, background jobs, test reports, import validation, and monitoring tools. Beginners often write long manual loops for these tasks. Manual loops are fine, but Python's standard library can make the intent shorter and less error-prone when used carefully.

## 📚 Concept Walkthrough

| Tool | Good Use | Watch Out |
|---|---|---|
| `Counter` | Count repeated values | Normalize values before counting |
| `defaultdict(list)` | Group records by key | Do not let missing keys hide bad data |
| `deque` | Queue or recent-item buffer | It is not a replacement for every list |
| Plain `dict` | Explicit validation | More code, but sometimes clearer |

## 💻 Code Example

This example groups fictional support jobs by owner and keeps a short queue of the oldest jobs to review.

```python
from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class SupportJob:
    job_id: str
    owner: str
    status: str
    age_minutes: int


def normalize(value: str) -> str:
    cleaned = value.strip().lower()
    if not cleaned:
        raise ValueError("text fields must not be blank")
    return cleaned


def review_jobs(jobs: list[SupportJob]) -> dict[str, object]:
    if not jobs:
        raise ValueError("at least one job is required")

    status_counts: Counter[str] = Counter()
    jobs_by_owner: defaultdict[str, list[str]] = defaultdict(list)
    oldest_jobs: deque[str] = deque(maxlen=3)

    for job in sorted(jobs, key=lambda item: item.age_minutes):
        owner = normalize(job.owner)
        status = normalize(job.status)
        status_counts[status] += 1
        jobs_by_owner[owner].append(job.job_id)
        oldest_jobs.append(job.job_id)

    return {
        "status_counts": dict(status_counts),
        "jobs_by_owner": dict(jobs_by_owner),
        "oldest_job_ids": list(oldest_jobs),
    }


def main() -> None:
    jobs = [
        SupportJob("JOB-1", "Ari", "open", 15),
        SupportJob("JOB-2", "Ari", "waiting", 80),
        SupportJob("JOB-3", "Bea", "open", 120),
        SupportJob("JOB-4", "Cy", "resolved", 240),
    ]
    print(review_jobs(jobs))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Counting unnormalized labels | Duplicate categories | Normalize before `Counter` |
| Using `defaultdict` for required fields | Missing data may look acceptable | Validate required input first |
| Assuming `deque(maxlen=3)` keeps the first three items | It keeps the most recent appended items | Name the ordering clearly |
| Sorting huge data without thinking | Extra memory and time | Stream or maintain a bounded queue when possible |

## 💡 Reminder

Use specialized collections when they communicate intent. If they hide the rule, write the rule explicitly.

## 🧼 Clean-Code Lens

- Convert specialized collections to plain `dict` or `list` at output boundaries.
- Keep grouping keys normalized and documented.
- Use `maxlen` when a recent-item or top-item buffer must stay bounded.
- Name queues by what their order means.
- Keep queue mutation inside one function when possible.

## 🧪 Practice Tasks

1. Change `oldest_jobs` to keep five IDs.
2. Add a count of jobs per owner.
3. Explain why `defaultdict(list)` is useful for grouping.
4. Rewrite the `Counter` part with a plain dictionary and compare clarity.

## ✅ Knowledge Check

1. What does `Counter` make clearer than a manual count loop?
2. Why should labels be normalized before counting?
3. What does `deque(maxlen=3)` do when a fourth item is appended?
4. Why convert `defaultdict` to `dict` before returning?
5. When might a plain dictionary be better than `defaultdict`?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: maxlen, owner counts, grouping folders, explicit loop
  WATCH: do not let convenience hide validation rules
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: tally intent, consistent keys, bounded buffer, output boundary, required fields
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `collections`](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 Standard Library: `collections.Counter`](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 Standard Library: `collections.deque`](https://docs.python.org/3.14/library/collections.html#collections.deque)

## 🧭 Takeaways

- `Counter` is a clear counting tool.
- `defaultdict(list)` is useful for grouping after validation.
- `deque` supports efficient queue-like workflows.
- Bounded buffers protect memory and clarify intent.
- Specialized tools should make rules easier to see.

