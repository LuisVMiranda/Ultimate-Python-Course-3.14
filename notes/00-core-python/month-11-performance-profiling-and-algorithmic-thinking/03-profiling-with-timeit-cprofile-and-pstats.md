# 03 - Profiling With timeit, cProfile, and pstats

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose between simple timing, `timeit`, and `cProfile`.
- Use `timeit.repeat()` to compare small pieces of code fairly.
- Use `cProfile` to find where a larger program spends time.
- Read the most important `pstats` columns without getting lost.
- Keep benchmark evidence separate from correctness tests.

## 🧠 Layman Explanation

Profiling is like watching a busy store for an hour instead of asking employees where they think time is lost. One person may say checkout is slow, another may blame inventory, and another may blame the door. A profile gives evidence: how many times each task happened and how much time each task used.

`timeit` is for timing a small repeated action. `cProfile` is for watching a bigger program run and reporting which functions used the most time. `pstats` is the report reader that sorts and filters profiler results.

> Mental model: use `timeit` for controlled experiments and `cProfile` for finding real bottlenecks in a running program.

## 🌍 Why This Matters

Professional performance work needs evidence that another developer can repeat. "It feels faster" is not enough for a code review. You need to show:

- What scenario you measured.
- Which command or function you ran.
- How many rows, records, files, or requests were involved.
- Which implementation was the baseline.
- Which function actually dominated runtime.

This matters in backend endpoints, CSV importers, report generators, automation jobs, and test suites that become slow enough to block teams.

## 📚 Concept Walkthrough

| Tool | Best Use | Watch Out For |
|---|---|---|
| `time.perf_counter()` | Simple timing around a real action | Easy to write unfair one-off measurements |
| `timeit` | Repeated timing of small snippets or callables | Setup cost and input generation can distort results |
| `cProfile` | Function-level profile of a larger run | Profiling adds overhead, so it is not a precise benchmark |
| `pstats` | Sorting and filtering profile output | Columns need interpretation before making decisions |

## 📊 Reading Common Profiler Columns

| Column | Plain Meaning | Typical Question |
|---|---|---|
| `ncalls` | How often the function ran | Is this function called more often than expected? |
| `tottime` | Time spent inside that function only | Is this function's own body expensive? |
| `cumtime` | Time spent in the function and its callees | Is this workflow expensive overall? |
| `percall` | Time divided by calls | Is each call expensive or just repeated many times? |

## 💻 Code Example: Compare and Profile a Region Summary

This example uses plain dictionaries because many real scripts begin with rows from CSV, JSON, or API responses.

```python
from collections import Counter
import cProfile
import io
import pstats
import timeit


def normalize_region(region: str) -> str:
    return " ".join(region.strip().casefold().split())


def summarize_regions(rows: list[dict[str, str]]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for row in rows:
        region = normalize_region(row.get("region", ""))
        if region:
            counts[region] += 1
    return counts


SAMPLE_ROWS = [
    {"region": " North "},
    {"region": "north"},
    {"region": "SOUTH"},
    {"region": " south  "},
] * 1_000


def benchmark_summary() -> None:
    timings = timeit.repeat(
        lambda: summarize_regions(SAMPLE_ROWS),
        repeat=5,
        number=200,
    )
    best_seconds_per_run = min(timings) / 200
    print(f"Best run: {best_seconds_per_run:.8f} seconds per summary")


def profile_summary() -> str:
    profiler = cProfile.Profile()
    profiler.enable()
    summarize_regions(SAMPLE_ROWS)
    profiler.disable()

    output = io.StringIO()
    stats = pstats.Stats(profiler, stream=output)
    stats.strip_dirs().sort_stats(pstats.SortKey.CUMULATIVE).print_stats(8)
    return output.getvalue()


def demo() -> None:
    benchmark_summary()
    print(profile_summary())


if __name__ == "__main__":
    demo()
```

`timeit.repeat()` gives a small timing experiment. `cProfile` gives a function-level report. In a real project, keep this measurement code in a `benchmarks/` or `tools/` folder so normal application logic stays readable.

## 🧪 Correctness Still Comes First

A profile cannot tell you whether the answer is right. It can only describe runtime behavior. Keep behavior checks separate.

```python
def test_summarize_regions_normalizes_case_and_spaces() -> None:
    rows = [
        {"region": " North "},
        {"region": "north"},
        {"region": "SOUTH"},
    ]

    result = summarize_regions(rows)

    assert result["north"] == 2
    assert result["south"] == 1
```

After this test passes, you can change internals with more confidence. If a performance change breaks this behavior, it is not an improvement.

## 🔐 Safety and Reliability Notes

Profiling often happens near real production data. Keep the evidence useful without leaking private information.

- Generate fake records when possible.
- Record input size and shape, not raw customer rows.
- Do not paste full profile output containing sensitive file paths into public issues.
- Use stable benchmark fixtures so results are repeatable.
- Run profiles on code paths that include validation, not only the happy path.

## ⚠️ Common Mistakes

- Using `cProfile` as a micro-benchmark when `timeit` is the better tool.
- Timing data generation instead of the function being compared.
- Trusting the average when one noisy run distorted the result.
- Sorting profiles only by `tottime` and missing expensive callees.
- Optimizing a helper that appears often but contributes little cumulative time.
- Deleting validation or logging to make a benchmark look better.

## 💡 Reminder

The goal of a profiler is not to shame a function. The goal is to decide where evidence says your attention belongs.

## 🧼 Clean-Code Lens

- Put benchmarks outside normal business modules.
- Name benchmark scenarios after the user task being measured.
- Keep test data deterministic and non-sensitive.
- Change one implementation detail per measurement.
- Compare before and after using the same input shape.
- Keep correctness tests fast enough to run often.

## 🧪 Practice Tasks

1. Create a list of 10,000 fake rows with `region` and `status` fields.
2. Write a function that counts rows by status.
3. Use `timeit.repeat()` to measure the function over five repeats.
4. Use `cProfile` and `pstats.SortKey.CUMULATIVE` to inspect the same function.
5. Write a short benchmark note that names the input size, Python version, command, and result.

## ✅ Knowledge Check

1. When should you prefer `timeit` over `cProfile`?
2. What does `cumtime` tell you that `tottime` may hide?
3. Why should benchmark data avoid real customer records?
4. Why should correctness tests stay separate from benchmark scripts?
5. What does it mean to change only one implementation detail before measuring again?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: deterministic fake rows, no private data, realistic size
END

TASK 2
BEGIN
  CONSIDER: Counter, loop, missing field policy, return value
END

TASK 3
BEGIN
  CONSIDER: repeat, number, best timing, same input
END

TASK 4
BEGIN
  CONSIDER: cProfile.Profile, pstats.Stats, SortKey.CUMULATIVE
END

TASK 5
BEGIN
  CONSIDER: Python version, input size, command, best result, caveat
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: small snippet, cumulative time, privacy, correctness guardrail, controlled change
END
```

## 🔗 Resources

- [Python 3.14 `timeit` documentation](https://docs.python.org/3.14/library/timeit.html)
- [Python 3.14 `profile` and `cProfile` documentation](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 `pstats` documentation](https://docs.python.org/3.14/library/profile.html#module-pstats)
- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)

## 🧭 Takeaways

- `timeit` helps compare small repeatable snippets.
- `cProfile` helps find bottlenecks in larger flows.
- `pstats` helps sort and filter profiler evidence.
- Correctness tests protect behavior while performance changes.
- Useful benchmark notes are repeatable, specific, and privacy-safe.

