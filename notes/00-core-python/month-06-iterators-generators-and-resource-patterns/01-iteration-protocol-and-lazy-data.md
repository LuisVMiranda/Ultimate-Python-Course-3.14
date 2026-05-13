# 01 - Iteration Protocol and Lazy Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain iteration in everyday language.
- Distinguish an iterable from an iterator.
- Use `iter()` and `next()` to understand what a `for` loop does.
- Build a small custom iterator for paged work.
- Recognize when lazy data processing helps memory use and reliability.

## 🧠 Layman Explanation

Iteration is like taking items from a checkout belt one at a time. You do not need to know how many items are behind the next divider. You only need a reliable way to ask for the next item until there are no more.

In Python, many things can be used this way: lists, strings, dictionaries, files, ranges, generators, and custom objects. A `for` loop works because Python knows how to ask each object for the next value.

> Mental model: iteration is a conversation that says, "Give me the next item," until the answer is, "There are no more."

## 🌍 Why This Matters

Real programs often process data that should not be loaded all at once:

- Large log files.
- CSV exports from vendors.
- API pages.
- User activity events.
- Search results.
- Sensor readings.

Lazy processing means the program works with one item, then the next, instead of building a giant list first. That can make tools faster to start, smaller in memory, and safer when input is messy.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Iterable | Something that can produce values one at a time | `list`, `dict`, `str`, `range`, file object |
| Iterator | The active object that remembers where it is | Result of `iter(records)` |
| `iter()` | Ask an iterable for an iterator | Prepare to consume values manually |
| `next()` | Ask an iterator for one more value | Inspect how a stream advances |
| `StopIteration` | Signal that the iterator is empty | Tells a `for` loop to stop |
| Lazy processing | Do work only when the next value is requested | Read a large file line by line |

Python's `for` loop calls `iter()` behind the scenes, then repeatedly asks for the next value. When the iterator raises `StopIteration`, the loop ends normally.

## 💻 Code Example

Start with a small manual example:

```python
ticket_ids = ["T-100", "T-101", "T-102"]
ticket_iterator = iter(ticket_ids)

print(next(ticket_iterator))
print(next(ticket_iterator))
print(next(ticket_iterator))
```

That is the manual version of:

```python
ticket_ids = ["T-100", "T-101", "T-102"]

for ticket_id in ticket_ids:
    print(ticket_id)
```

Most code should use the `for` loop because it is clearer. Use `iter()` and `next()` when you need to understand or control the mechanics.

## 🧾 Realistic Example: Paged Work Queue

Imagine a support tool receives pages of ticket IDs from an internal system. This beginner version uses local pages, but the same idea prepares you for APIs later.

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TicketPage:
    page_number: int
    ticket_ids: list[str]


class TicketPageIterator:
    def __init__(self, pages: list[TicketPage]) -> None:
        self._pages = pages
        self._page_index = 0
        self._ticket_index = 0

    def __iter__(self) -> "TicketPageIterator":
        return self

    def __next__(self) -> str:
        while self._page_index < len(self._pages):
            current_page = self._pages[self._page_index]

            if self._ticket_index < len(current_page.ticket_ids):
                ticket_id = current_page.ticket_ids[self._ticket_index]
                self._ticket_index += 1
                return ticket_id

            self._page_index += 1
            self._ticket_index = 0

        raise StopIteration


pages = [
    TicketPage(page_number=1, ticket_ids=["T-100", "T-101"]),
    TicketPage(page_number=2, ticket_ids=[]),
    TicketPage(page_number=3, ticket_ids=["T-102"]),
]

for ticket_id in TicketPageIterator(pages):
    print(ticket_id)
```

This class is intentionally more verbose than most beginner code. It shows the moving parts that generators will simplify in a later lesson.

## ⚙️ Lazy Versus Eager

| Approach | What Happens | Good For | Risk |
|---|---|---|---|
| Eager list | Build all results now | Small results reused many times | Memory grows with input size |
| Lazy iterator | Produce one result when requested | Large files, streams, pipelines | Can be consumed only once unless recreated |
| Manual `next()` | Pull one item at a time yourself | Parsers, advanced control | Easy to make code harder to read |
| `for` loop | Pull until exhausted | Most everyday iteration | Less manual control |

Use lists when you truly need all values at once. Use lazy iteration when data can be handled one record at a time.

## 🔐 Safety And Reliability Lens

Iteration often sits at the boundary between your code and outside data. Treat each incoming value as untrusted:

- A file line may be blank.
- A CSV row may have missing fields.
- An API page may be empty.
- A value may be too large, too small, or malformed.
- A stream may end earlier than expected.

Validate each item before passing it deeper into the program. Do not let one bad item corrupt the whole run unless the task truly requires all-or-nothing behavior.

## ⚠️ Common Mistakes

- Calling `next()` too many times without handling the end of the iterator.
- Reusing an iterator after it has already been consumed.
- Building a giant list when a `for` loop over the source would work.
- Hiding too much state inside a custom iterator.
- Treating every iterable as if it can be indexed with `[0]`.
- Catching `StopIteration` inside normal `for` loop code when the loop already handles it.

## 💡 Reminder

An iterable can start the trip. An iterator is the active trip in progress.

## 🧼 Clean-Code Lens

- Prefer `for item in items` for ordinary loops.
- Use `iter()` and `next()` only when they make the control flow clearer.
- Keep iterator state small and private.
- Validate streamed values near the boundary.
- Recreate an iterator when you need to loop again.
- Avoid mixing iteration mechanics with unrelated business rules.

## 🧪 Practice Tasks

1. Create a list of invoice IDs and use `iter()` plus `next()` to print the first two IDs.
2. Rewrite the same logic as a `for` loop.
3. Write a `first_valid_email(values: list[str]) -> str | None` function that returns the first value containing `"@"`.
4. Explain why `first_valid_email()` can stop early instead of checking every value.
5. Sketch a custom iterator that would return order IDs across multiple pages.

## ✅ Knowledge Check

1. What is the difference between an iterable and an iterator?
2. What does a `for` loop do with `iter()` and `next()` behind the scenes?
3. Why can lazy processing reduce memory use?
4. What happens when an iterator raises `StopIteration` inside a normal `for` loop?
5. Why should streamed records be validated one at a time?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: list, iter, next, first values
END

TASK 2
BEGIN
  CONSIDER: for loop, same output, clearer style
END

TASK 3
BEGIN
  CONSIDER: loop, strip, contains @, return early, None fallback
END

TASK 4
BEGIN
  CONSIDER: first match, no need for later records, efficiency
END

TASK 5
BEGIN
  CONSIDER: page index, item index, StopIteration, private state
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: can be iterated, remembers position, loop protocol, one-at-a-time memory, exhaustion, validation boundary
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Iterators](https://docs.python.org/3.14/tutorial/classes.html#iterators)
- [Python 3.14 Data Model: `object.__iter__`](https://docs.python.org/3.14/reference/datamodel.html#object.__iter__)
- [Python 3.14 Built-in Functions: `iter()`](https://docs.python.org/3.14/library/functions.html#iter)
- [Python 3.14 Built-in Functions: `next()`](https://docs.python.org/3.14/library/functions.html#next)

## 🧭 Takeaways

- Python iteration is based on `iter()`, `next()`, and `StopIteration`.
- A `for` loop hides the low-level mechanics for readability.
- Lazy iteration helps with large or uncertain data.
- Iterators are usually consumed once.
- Validate each external record before trusting it.

