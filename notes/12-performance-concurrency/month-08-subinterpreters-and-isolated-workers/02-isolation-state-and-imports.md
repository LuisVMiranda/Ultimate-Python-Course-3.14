# Isolation, State, and Imports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what interpreter isolation means for imports, globals, and module state.
- Avoid relying on shared mutable objects across interpreter workers.
- Design worker functions that receive explicit inputs and return explicit outputs.
- Recognize why hidden global state makes isolated workers harder to trust.

## 🧠 Layman Explanation

If two people work in separate locked rooms, each person must bring their own notebook. One person can write `total = 10` in their notebook, but that does not change the other person's notebook.

Subinterpreters work the same way. Each interpreter has its own runtime state. Imports, module globals, and objects created in one interpreter are not automatically the same objects in another interpreter.

> Key mental model: if a worker needs information, pass it in; do not hope it can see your room.

## 🌍 Why This Matters

Hidden shared state is one of the fastest ways to make concurrent code unreliable. Subinterpreter isolation helps by forcing explicit boundaries, but it also exposes sloppy design. Code that depends on global variables, open handles, or imported module state being shared can fail or behave differently when moved into isolated workers.

Professional worker design usually looks boring on purpose: validate inputs, do one calculation, return a plain result, and let the parent coordinate everything else.

| Boundary | Thread Habit | Subinterpreter Habit |
|---|---|---|
| Imports | Imported module object may be shared in the same interpreter. | Each interpreter imports separately. |
| Globals | Mutable globals are visible to threads in the same interpreter. | Globals are interpreter-local. |
| Results | Threads may append to a shared list. | Workers return results to the parent. |
| Configuration | Threads may read a shared settings object. | Pass needed settings explicitly. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Module state | Values stored in a module after import. | Caches, constants, counters, and clients. |
| Explicit input | Data passed as function arguments. | Makes worker behavior testable. |
| Explicit output | Data returned from the worker. | Lets the parent aggregate safely. |
| Hidden dependency | A value the function uses but does not receive. | Makes isolated execution fragile. |

## 💻 Code Example

This example uses ordinary function calls so the design is easy to see. The same shape is what you want before moving work into an interpreter pool.

```python
from __future__ import annotations

from dataclasses import dataclass


TAX_RATE = 0.08


@dataclass(frozen=True)
class InvoiceSummary:
    invoice_id: str
    subtotal_cents: int
    tax_cents: int
    total_cents: int


def summarize_invoice(invoice_id: str, item_cents: tuple[int, ...], tax_rate: float) -> InvoiceSummary:
    if not invoice_id.strip():
        raise ValueError("invoice_id is required")
    if any(amount < 0 for amount in item_cents):
        raise ValueError("item amounts must not be negative")

    subtotal = sum(item_cents)
    tax = round(subtotal * tax_rate)
    return InvoiceSummary(
        invoice_id=invoice_id,
        subtotal_cents=subtotal,
        tax_cents=tax,
        total_cents=subtotal + tax,
    )


def main() -> None:
    summary = summarize_invoice("INV-100", (1299, 2500, 799), TAX_RATE)
    print(summary)


if __name__ == "__main__":
    main()
```

The function receives `tax_rate` explicitly even though a module constant exists. That makes the boundary obvious and prepares the code for isolated execution.

## ⚠️ Common Mistakes

- Letting workers read a mutable global settings object.
- Opening a file or network client in the parent and expecting another interpreter to reuse it.
- Returning large raw records when a small summary would be enough.
- Using imports for side effects that workers secretly depend on.
- Treating isolation as a substitute for clear function design.

## 💡 Reminder

Isolation rewards boring functions: explicit arguments in, explicit result out.

## 🧼 Clean-Code Lens

- Treat every worker as if it were called in a fresh Python room.
- Pass configuration values instead of reading mutable globals.
- Return dataclasses or dictionaries made of simple values.
- Keep file writing, logging, and report formatting in the parent when possible.
- Write normal unit tests before adding concurrency.

## 🧪 Practice Tasks

1. Modify `summarize_invoice()` to receive a discount rate explicitly.
2. Add validation that `tax_rate` must be between `0` and `1`.
3. Write a note explaining why `TAX_RATE` is less flexible than an argument.
4. Create two summaries with different tax rates and compare totals.
5. Refactor a worker-like function from an older lesson to remove one hidden global dependency.

## ✅ Knowledge Check

1. What does interpreter isolation mean for module globals?
2. Why is explicit input important for isolated workers?
3. Why should workers usually return summaries instead of mutating shared lists?
4. What is one hidden dependency that would make worker code fragile?
5. Why should you test the function before adding an interpreter pool?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: interpreter-local state, function arguments, returned summaries, mutable globals, unit tests first
  WATCH: do not rely on parent-owned objects
END

PRACTICE
BEGIN
  ADD: discount parameter and tax validation
  COMPARE: different explicit settings
  REFACTOR: remove hidden globals
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `concurrent.interpreters` isolation](https://docs.python.org/3.14/library/concurrent.interpreters.html)
- [Official Python 3.14 documentation: `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Official Python tutorial: modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Official Python documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Subinterpreters have separate runtime state.
- Worker functions should not depend on parent-owned mutable globals.
- Explicit inputs and outputs are easier to test and easier to move across isolation boundaries.
- Clean isolated-worker design starts before any concurrency API appears.
