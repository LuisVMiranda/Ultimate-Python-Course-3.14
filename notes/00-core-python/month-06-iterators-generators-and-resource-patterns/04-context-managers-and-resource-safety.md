# 04 - Context Managers and Resource Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain context managers in everyday language.
- Use `with` statements to manage files safely.
- Describe what `__enter__()` and `__exit__()` do.
- Build a small context manager with `contextlib.contextmanager`.
- Apply resource-safety habits to file cleanup pipelines.

## 🧠 Layman Explanation

A context manager is like borrowing a key from a front desk. You check it out, use the room, and return the key even if something unexpected happens while you are inside.

In Python, the `with` statement is the checkout-and-return pattern. It starts a resource, runs a block of code, and then cleans up the resource.

> Mental model: `with` means "set this up, run the block, then clean it up no matter how the block ends."

## 🌍 Why This Matters

Files, network connections, locks, temporary folders, database sessions, and test patches all need reliable cleanup. If cleanup does not happen, programs can leak file handles, keep locks, corrupt output, or leave temporary data behind.

Beginner scripts often work on small examples even when they forget cleanup. Professional code needs cleanup to be automatic and boring.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Context manager | Object that manages setup and cleanup | File object returned by `open()` |
| `with` statement | Runs code inside a managed context | `with path.open() as file:` |
| `__enter__()` | Setup step | Open or prepare resource |
| `__exit__()` | Cleanup step | Close or release resource |
| `contextlib.contextmanager` | Helper for generator-based context managers | Small custom resource patterns |

The `with` statement is usually clearer and safer than manually calling `close()`.

## 💻 Code Example

```python
from pathlib import Path


def read_non_empty_lines(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]
```

The file is closed when the block ends, even if an error happens while reading.

## 🧾 Realistic Example: Safe Output Writer

When a cleanup tool writes output, it should keep input and output paths separate and use explicit encoding.

```python
from pathlib import Path


def write_report(output_path: Path, lines: list[str]) -> None:
    if output_path.exists() and output_path.is_dir():
        raise IsADirectoryError(f"Output path is a directory: {output_path.name}")

    with output_path.open("w", encoding="utf-8", newline="\n") as file:
        for line in lines:
            file.write(f"{line}\n")
```

The error message uses `output_path.name` instead of the full path to avoid exposing private folder details.

## 🧰 Custom Context Manager With `contextlib`

Use `contextlib.contextmanager` for small context managers. The code before `yield` is setup. The code after `yield` is cleanup.

```python
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


@contextmanager
def temporary_report_folder() -> Iterator[Path]:
    with TemporaryDirectory() as folder_name:
        folder = Path(folder_name)
        yield folder
```

This context manager lets tests create temporary report folders without manually deleting them.

## 🔄 Cleanup Even When Errors Happen

```python
from contextlib import contextmanager
from time import perf_counter
from collections.abc import Iterator


@contextmanager
def measured_step(step_name: str) -> Iterator[None]:
    started_at = perf_counter()
    try:
        yield
    finally:
        elapsed_seconds = perf_counter() - started_at
        print(f"{step_name} finished in {elapsed_seconds:.3f}s")
```

The `finally` block runs even if the block raises an exception. In production code, use logging instead of `print()` for operational events.

## ⚖️ Context Manager Choices

| Need | Common Tool | Example |
|---|---|---|
| Open a file | File object context manager | `with path.open(...) as file:` |
| Temporary folder | `tempfile.TemporaryDirectory` | Test file output safely |
| Small custom setup/cleanup | `contextlib.contextmanager` | Measure or prepare a resource |
| Many optional resources | `contextlib.ExitStack` | Open several files safely |
| Async setup/cleanup | `contextlib.asynccontextmanager` | Later async lessons |

## 🔐 Safety And Reliability Lens

Resource management is a security and reliability issue:

- Open files should close promptly.
- Output paths should not overwrite sensitive input by accident.
- Temporary files should not leak private sample data.
- Error messages should avoid full private paths unless debugging locally.
- Cleanup code should not suppress exceptions accidentally.

When using `contextlib.contextmanager`, re-raise exceptions if you only log them. Swallowing errors can make a broken cleanup job look successful.

## ⚠️ Common Mistakes

- Calling `open()` without a `with` statement.
- Forgetting `encoding="utf-8"` for text files.
- Writing output to the same path that is being read.
- Catching exceptions inside a context manager and not re-raising them.
- Using a custom context manager when a built-in one already exists.
- Printing sensitive full paths in user-facing errors.

## 💡 Reminder

If your code borrows a resource, make the return path automatic.

## 🧼 Clean-Code Lens

- Use `with` for files and temporary resources.
- Keep file reading and writing separate from parsing rules.
- Prefer `pathlib.Path` for paths.
- Use explicit encodings for text.
- Keep custom context managers narrow and well named.
- Do not use context managers to hide unrelated business logic.

## 🧪 Practice Tasks

1. Write a function that reads UTF-8 lines from a `Path` using `with`.
2. Write a function that writes cleaned rows to a different output `Path`.
3. Add a guard that rejects using the same input and output path.
4. Use `TemporaryDirectory` in a small test plan for output writing.
5. Sketch a `contextmanager` that prints or logs when a cleanup step starts and ends.

## ✅ Knowledge Check

1. What problem does a `with` statement solve?
2. What is the role of `__enter__()`?
3. What is the role of `__exit__()`?
4. Why should file examples specify UTF-8?
5. Why is swallowing exceptions inside cleanup code dangerous?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Path.open, read mode, encoding utf-8, strip lines
END

TASK 2
BEGIN
  CONSIDER: output Path, write mode, newline policy, one row per line
END

TASK 3
BEGIN
  CONSIDER: resolve paths, compare, ValueError
END

TASK 4
BEGIN
  CONSIDER: tempfile, create output, assert content, automatic cleanup
END

TASK 5
BEGIN
  CONSIDER: contextmanager, try, yield, finally
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: automatic cleanup, setup, release, predictable text, hidden failure
END
```

## 🔗 Resources

- [Python 3.14 Reference: The `with` statement](https://docs.python.org/3.14/reference/compound_stmts.html#the-with-statement)
- [Python 3.14 `contextlib` documentation](https://docs.python.org/3.14/library/contextlib.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)

## 🧭 Takeaways

- Context managers make setup and cleanup reliable.
- Files should usually be opened inside `with` blocks.
- `contextlib.contextmanager` is useful for small custom cleanup patterns.
- Cleanup code should not hide real failures.
- Safe file examples use explicit paths, encodings, and output boundaries.

