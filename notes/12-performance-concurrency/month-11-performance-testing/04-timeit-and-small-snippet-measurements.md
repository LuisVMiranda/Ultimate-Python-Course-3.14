# `timeit` and Small Snippet Measurements

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `timeit` for small Python snippets.
- Explain why `timeit` repeats work and reports best runs.
- Understand the garbage-collection caveat in `timeit`.
- Avoid overgeneralizing tiny snippet results.

## 🧠 Layman Explanation

`timeit` is a specialized stopwatch for tiny pieces of Python code. It runs the snippet many times because a single tiny operation is too small to time well.

> Key mental model: `timeit` is good for small controlled snippets, not for proving a whole application is fast.

## 🌍 Why This Matters

Python developers often compare small alternatives: membership tests, string building, dictionary lookups, or helper calls. `timeit` helps avoid common timing traps, but it still needs careful interpretation. A tiny win in a snippet may not matter in the real program if that snippet is not on the hot path.

| Good `timeit` Use | Weak `timeit` Use |
|---|---|
| Compare two small expressions with the same setup. | Time a full application workflow. |
| Check whether a micro-optimization is measurable. | Replace profiling. |
| Repeat the same snippet under local conditions. | Claim universal speed across machines. |
| Inspect several repeats. | Trust one number blindly. |

## 📚 Concept Walkthrough

The official `timeit` module uses `time.perf_counter()` as its default timer. From the command line, it can choose a suitable loop count automatically. From Python code, you decide the number of executions or use a `Timer` helper such as `autorange()`.

The documentation also warns that `timeit()` temporarily disables garbage collection by default. That makes many independent timings more comparable, but it can hide costs if garbage collection matters for the workload.

## 💻 Code Example: Compare Two Small Snippets

```python
from __future__ import annotations

import timeit


def compare_membership() -> None:
    setup = """
allowed_list = [f"ROLE-{number}" for number in range(100)]
allowed_set = set(allowed_list)
target = "ROLE-77"
"""
    list_timer = timeit.Timer("target in allowed_list", setup=setup)
    set_timer = timeit.Timer("target in allowed_set", setup=setup)

    loops, _ = list_timer.autorange()
    list_samples = list_timer.repeat(repeat=5, number=loops)
    set_samples = set_timer.repeat(repeat=5, number=loops)

    print(f"loops per repeat: {loops}")
    print(f"list membership best: {min(list_samples) / loops:.12f} seconds per check")
    print(f"set membership best:  {min(set_samples) / loops:.12f} seconds per check")
    print("Limit: this compares one small snippet, not the whole authorization design.")


if __name__ == "__main__":
    compare_membership()
```

## ⚠️ Common Mistakes

- Timing a snippet that is not important in the real workload.
- Forgetting that setup code is separate from measured code.
- Comparing snippets that do different work.
- Reporting the fastest value without saying it is the fastest repeated value.
- Forgetting that garbage collection behavior may matter for allocation-heavy code.

## 💡 Reminder

Use `timeit` to answer small questions, then return to profiling and real workload benchmarks for bigger decisions.

## 🧼 Clean-Code Lens

- Keep setup identical for both snippets.
- Name the comparison clearly.
- Report loops and repeats.
- Include a limitation note.
- Avoid secrets, real user identifiers, or live services in snippets.

## 🧪 Practice Tasks

1. Compare `str.startswith("SKU-")` with slicing for a fictional SKU validation snippet.
2. Add a third role container such as a tuple and compare its samples.
3. Re-run the script and observe whether the exact values change.
4. Add a note explaining why set membership may be faster but still requires correct data modeling.

## ✅ Knowledge Check

1. What kind of work is `timeit` best suited for?
2. What does `autorange()` help determine?
3. Why does the example divide sample time by loops?
4. Why can garbage collection matter in some benchmarks?
5. Why should a snippet benchmark not replace profiling?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: small snippets, loop count, per-check estimate, allocation cost, hot path evidence
  WATCH: tiny benchmark wins may not matter in application design
END

PRACTICE
BEGIN
  COMPARE: startswith, slicing, tuple
  NOTE: correctness and modeling before micro-optimization
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `timeit`](https://docs.python.org/3.14/library/timeit.html)
- [Official Python 3.14 documentation: `time.perf_counter()`](https://docs.python.org/3.14/library/time.html#time.perf_counter)
- [Official Python 3.14 documentation: `gc`](https://docs.python.org/3.14/library/gc.html)

## 🧭 Takeaways

- `timeit` is a focused tool for small code snippets.
- Setup, loops, repeats, and sample interpretation matter.
- The best repeated value can be useful, but the full sample list still matters.
- Snippet benchmarks do not replace workload benchmarks or profilers.
