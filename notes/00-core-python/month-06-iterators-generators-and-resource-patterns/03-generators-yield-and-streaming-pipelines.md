# 03 - Generators, `yield`, and Streaming Pipelines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain generators in everyday language.
- Write a generator function with `yield`.
- Build a small streaming pipeline from multiple generator functions.
- Use `yield from` to pass through values from another iterable.
- Keep streaming code testable, safe, and memory-aware.

## 🧠 Layman Explanation

A generator is like a kitchen that serves one plate at a time instead of putting the entire buffet on the table. The kitchen remembers where it left off. When someone asks for the next plate, it continues from that point.

In Python, a generator function uses `yield` instead of `return` for each produced value. It pauses after each `yield` and resumes when the next value is requested.

> Mental model: `yield` means "send this value now, and remember where to continue later."

## 🌍 Why This Matters

Generators are useful when programs handle streams:

- Lines from a log file.
- Rows from a CSV export.
- Pages from an API.
- Events from a queue.
- Records in a data cleanup job.

They also encourage good design. Each generator can do one job: read, parse, filter, transform, or summarize. That keeps pipelines easier to test and change.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Generator function | Function that contains `yield` | Creates an iterator when called |
| `yield` | Produce one value and pause | Stream rows one at a time |
| `return` in generator | Stop the generator | End the stream |
| `yield from` | Yield every value from another iterable | Delegate to a helper source |
| Pipeline | Several steps connected by iterables | Read, clean, filter, report |

A generator function does not run immediately when called. It returns a generator object. The body runs as values are requested.

## 💻 Code Example

```python
def ticket_numbers(prefix: str, count: int):
    for number in range(1, count + 1):
        yield f"{prefix}-{number:03}"


for ticket_id in ticket_numbers("SUPPORT", 3):
    print(ticket_id)
```

The function can produce many IDs without building a list first.

## 🧾 Realistic Example: Streaming Cleanup Pipeline

Suppose a vendor sends pipe-separated records:

```text
P-100 | Office Chair | furniture | 129.90
P-101 |  | furniture | 89.00
P-102 | Desk Lamp | lighting | invalid
```

The program should keep valid rows and skip bad ones.

```python
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True, slots=True)
class ProductRecord:
    sku: str
    name: str
    category: str
    price: Decimal


def parse_product_line(line: str) -> ProductRecord | None:
    parts = [part.strip() for part in line.split("|")]
    if len(parts) != 4:
        return None

    sku, name, category, raw_price = parts
    if not sku or not name or not category:
        return None

    try:
        price = Decimal(raw_price)
    except InvalidOperation:
        return None

    if price < Decimal("0"):
        return None

    return ProductRecord(
        sku=sku.upper(),
        name=name.title(),
        category=category.lower(),
        price=price,
    )


def iter_valid_products(lines):
    for line_number, line in enumerate(lines, start=1):
        record = parse_product_line(line)
        if record is None:
            continue
        yield record
```

The parser is separate from the generator. That makes the parsing rule easy to test by itself.

## 🔗 Pipeline Steps

Add small generators for each step:

```python
def iter_category(records, category: str):
    wanted = category.strip().lower()
    for record in records:
        if record.category == wanted:
            yield record


def iter_price_labels(records):
    for record in records:
        yield f"{record.sku}: {record.name} costs {record.price:.2f}"


raw_lines = [
    "P-100 | Office Chair | furniture | 129.90",
    "P-101 | Desk Lamp | lighting | 24.50",
]

records = iter_valid_products(raw_lines)
furniture = iter_category(records, "furniture")
labels = iter_price_labels(furniture)

for label in labels:
    print(label)
```

Each step receives an iterable and yields another stream.

## 🧭 `yield from`

Use `yield from` when one generator should pass through values from another iterable.

```python
def iter_lines_from_batches(batches: list[list[str]]):
    for batch in batches:
        yield from batch
```

This is clearer than writing an inner loop when the purpose is simply delegation.

## 📊 Streaming Pipeline Tradeoffs

| Benefit | Tradeoff | Good Habit |
|---|---|---|
| Lower memory use | Harder to inspect all values at once | Convert to `list()` only in tests or small debugging |
| Composable steps | A consumed stream is gone | Recreate the source when needed |
| Early output | Errors may happen mid-stream | Validate and count failures intentionally |
| Clean separation | Too many tiny steps can feel scattered | Name each step after its business purpose |

## 🔐 Safety And Reliability Lens

Streaming code often sees untrusted data. Keep the policy explicit:

- Bad rows are skipped only if skipping is acceptable.
- Skipped rows should usually be counted.
- Raw private values should not be printed in errors.
- Decimal money-like values should not use `float`.
- File reading should happen in a context manager, covered in the next lesson.

## ⚠️ Common Mistakes

- Expecting a generator function to run before iteration starts.
- Reusing a consumed generator and wondering why it produces nothing.
- Hiding parsing errors by silently skipping everything.
- Mixing file reading, parsing, filtering, and printing in one generator.
- Returning a list from a function that is supposed to stream.
- Using `float` for money-like cleanup examples.

## 💡 Reminder

One generator step should have one job: produce, parse, filter, transform, or summarize.

## 🧼 Clean-Code Lens

- Keep parsing as a pure function when possible.
- Let generator functions connect pure functions into a stream.
- Name generator functions with `iter_` when they return an iterator.
- Use `Decimal` for money-like values.
- Count rejected records at a higher level when the report needs accountability.
- Avoid side effects inside transformation generators.

## 🧪 Practice Tasks

1. Write a generator that yields non-empty stripped lines from a list of strings.
2. Write a parser that turns `"name,email"` into a small tuple when the email contains `"@"`.
3. Write a generator that yields only valid parsed contacts.
4. Add a generator that yields only contacts whose email ends with `".com"`.
5. Explain where you would count skipped rows and why.

## ✅ Knowledge Check

1. What does `yield` do differently from `return`?
2. Why does calling a generator function not immediately run the body?
3. What is one advantage of a streaming pipeline?
4. What is one risk of silently skipping malformed records?
5. When is `yield from` clearer than a nested loop?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: for line, strip, if cleaned, yield cleaned
END

TASK 2
BEGIN
  CONSIDER: split once, trim fields, validate @, None for invalid
END

TASK 3
BEGIN
  CONSIDER: parser helper, if parsed is not None, yield
END

TASK 4
BEGIN
  CONSIDER: email lower, endswith .com, yield matching contact
END

TASK 5
BEGIN
  CONSIDER: reporting layer, accountability, malformed count
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pause and resume, lazy execution, lower memory, hidden data quality loss, delegation
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Generators](https://docs.python.org/3.14/tutorial/classes.html#generators)
- [Python 3.14 Reference: Yield expressions](https://docs.python.org/3.14/reference/expressions.html#yield-expressions)
- [Python 3.14 `itertools` documentation](https://docs.python.org/3.14/library/itertools.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Generators produce values lazily with `yield`.
- Streaming pipelines are built from small iterable steps.
- Pure parsers are easier to test than generators with hidden side effects.
- Bad external records need an explicit policy.
- `yield from` is useful for delegating to another iterable.

