# 05 - Decorators and Cross-Cutting Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain decorators in everyday language.
- Write a simple function decorator.
- Use `functools.wraps()` to preserve function metadata.
- Recognize appropriate decorator use cases.
- Avoid decorators that hide control flow, security decisions, or errors.

## 🧠 Layman Explanation

A decorator is like putting a clear protective sleeve around an ID card. The card is still the important thing, but the sleeve adds a small extra behavior: protection, a badge color, or a scan mark.

In Python, a decorator is a function that receives another function and returns a replacement function. The replacement usually calls the original function while adding something before, after, or around it.

> Mental model: a decorator wraps a function to add one narrow behavior without rewriting the function body.

## 🌍 Why This Matters

Decorators appear in web frameworks, test frameworks, caching, logging, timing, permissions, validation, and command-line tools. You do not need advanced decorators yet, but you should understand the basic shape before frameworks use them heavily.

Professional caution matters here. Decorators can make code elegant, but they can also hide behavior. A beginner should use them for simple cross-cutting behavior, not for every rule in a program.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Decorator | Function that wraps another function | Add timing to a cleanup step |
| Wrapper | Inner function that replaces the original | Runs before/after original call |
| `@decorator` syntax | Shortcut for reassigning a function | `clean = trace(clean)` |
| `functools.wraps()` | Preserves metadata from original function | Keeps name, docstring, annotations |
| Cross-cutting behavior | Behavior many functions may share | Timing, tracing, caching, validation |

The `@decorator` line is syntax. The real idea is one function receiving and returning another function.

## 💻 Code Example

```python
from collections.abc import Callable
from functools import wraps
from time import perf_counter


def timed_step(function: Callable[..., object]) -> Callable[..., object]:
    @wraps(function)
    def wrapper(*args: object, **kwargs: object) -> object:
        started_at = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            elapsed_seconds = perf_counter() - started_at
            print(f"{function.__name__} took {elapsed_seconds:.3f}s")

    return wrapper


@timed_step
def normalize_names(names: list[str]) -> list[str]:
    return [name.strip().title() for name in names if name.strip()]
```

The decorator adds timing. The original function still focuses only on name cleanup.

## 🔍 The Same Code Without `@`

This:

```python
@timed_step
def load_records() -> list[str]:
    return ["one", "two"]
```

Means roughly:

```python
def load_records() -> list[str]:
    return ["one", "two"]


load_records = timed_step(load_records)
```

That is why decorators should be easy to understand. They replace the name with a wrapped function.

## 🧾 Realistic Example: Safe Row Count Tracing

Suppose a cleanup toolkit wants to report counts without printing private row contents.

```python
from collections.abc import Callable, Iterable
from functools import wraps
from typing import TypeVar


T = TypeVar("T")


def counted_records(function: Callable[..., Iterable[T]]) -> Callable[..., list[T]]:
    @wraps(function)
    def wrapper(*args: object, **kwargs: object) -> list[T]:
        records = list(function(*args, **kwargs))
        print(f"{function.__name__} produced {len(records)} records")
        return records

    return wrapper


@counted_records
def valid_categories(categories: list[str]) -> Iterable[str]:
    for category in categories:
        cleaned = category.strip().lower()
        if cleaned:
            yield cleaned
```

This example is useful for small data and teaching, but notice the tradeoff: the decorator converts the iterable into a list so it can count records. That means it is not appropriate for large streams. A streaming-safe version would count inside the pipeline or log counts after writing output.

## ⚖️ Good And Bad Decorator Uses

| Use Case | Decorator Fit? | Reason |
|---|---:|---|
| Timing a function in a local tool | Good | Adds one cross-cutting behavior |
| Preserving function metadata with `wraps()` | Required habit | Helps debugging and tools |
| Hiding authorization rules | Risky for beginners | Security behavior should be explicit |
| Catching every exception and returning `None` | Bad | Hides failures |
| Retrying network calls | Later topic | Needs careful limits and logging |
| Validating simple arguments | Sometimes | Must keep errors clear |

## 🔐 Safety And Reliability Lens

Decorators can change behavior at a distance. Be careful when decorators touch:

- User input.
- File paths.
- Authentication or authorization.
- Money-like values.
- Network requests.
- Exceptions.
- Logging.

For beginner code, decorators should not decide whether private data is safe, whether a user has permission, or whether an error can be ignored. Keep those decisions explicit until you have stronger design patterns.

## ⚠️ Common Mistakes

- Forgetting `functools.wraps()` and losing the original function name.
- Writing decorators before a plain function would be clearer.
- Catching broad exceptions inside wrappers and hiding bugs.
- Logging raw arguments that may contain secrets or personal data.
- Changing return types unexpectedly.
- Applying a decorator to streaming data and accidentally loading everything into memory.

## 💡 Reminder

A good beginner decorator adds one visible, boring behavior. It should not become a secret second program.

## 🧼 Clean-Code Lens

- Use `functools.wraps()` on wrappers.
- Keep decorator names honest: `timed_step`, `requires_admin`, `cached_result`.
- Avoid decorators that change the return type unless the name and documentation make it obvious.
- Do not log raw arguments by default.
- Prefer explicit code for security-sensitive decisions.
- Test decorated behavior and original business logic separately when possible.

## 🧪 Practice Tasks

1. Write a decorator that prints a function's name before calling it.
2. Add `functools.wraps()` and inspect why the wrapped function keeps its name.
3. Write a timing decorator for a small cleanup function.
4. Explain why logging all function arguments can leak private data.
5. Identify one function from a previous lesson that should not be decorated yet and explain why.

## ✅ Knowledge Check

1. What does a decorator receive and return?
2. What does `@decorator` syntax do conceptually?
3. Why is `functools.wraps()` important?
4. What is one security risk of a careless logging decorator?
5. Why can decorators be risky for streaming pipelines?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: outer function, wrapper, call original, return result
END

TASK 2
BEGIN
  CONSIDER: wraps, __name__, docstring, metadata
END

TASK 3
BEGIN
  CONSIDER: perf_counter, try/finally, elapsed time
END

TASK 4
BEGIN
  CONSIDER: secrets, personal data, file paths, raw records
END

TASK 5
BEGIN
  CONSIDER: clarity, validation, security decision, return type
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: function in/function out, reassignment, metadata, private arguments, forced materialization
END
```

## 🔗 Resources

- [Python 3.14 `functools.wraps()` documentation](https://docs.python.org/3.14/library/functools.html#functools.wraps)
- [Python 3.14 Glossary: Decorator](https://docs.python.org/3.14/glossary.html#term-decorator)
- [Python 3.14 Tutorial: Defining Functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)
- [Python 3.14 `time.perf_counter()` documentation](https://docs.python.org/3.14/library/time.html#time.perf_counter)

## 🧭 Takeaways

- Decorators wrap functions to add narrow behavior.
- `@decorator` syntax replaces the original function name with the wrapped version.
- `functools.wraps()` preserves useful function metadata.
- Decorators can hide behavior, so use them sparingly.
- Never log raw sensitive arguments casually.

