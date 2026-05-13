# 02 - Comprehensions and Generator Expressions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain comprehensions in everyday language.
- Build list, set, and dictionary comprehensions.
- Decide when a normal loop is clearer than a comprehension.
- Use generator expressions for lazy transformations.
- Avoid unreadable or memory-heavy comprehension patterns.

## 🧠 Layman Explanation

A comprehension is like a small assembly instruction: "For each item in this pile, keep or transform it into a new pile." Instead of writing several lines with `append()`, you write the transformation in one focused expression.

Comprehensions are useful when the job is simple and regular. If the job needs several decisions, error handling, logging, or comments, a normal loop is often better.

> Mental model: a comprehension is a compact recipe for making a new collection from an old one.

## 🌍 Why This Matters

Professional Python code uses comprehensions often. They appear in data cleanup, reporting, validation, web responses, tests, and automation scripts.

Good comprehensions make code shorter and clearer. Bad comprehensions hide too much logic in one line and become harder to review. A junior developer should know both how to write them and when to stop.

## 📚 Concept Walkthrough

| Form | Creates | Example Shape | Typical Use |
|---|---|---|---|
| List comprehension | `list` | `[clean(x) for x in values]` | Keep ordered transformed values |
| Set comprehension | `set` | `{x.lower() for x in tags}` | Remove duplicates |
| Dict comprehension | `dict` | `{row["id"]: row for row in rows}` | Build lookup tables |
| Generator expression | Iterator | `(clean(x) for x in values)` | Stream values lazily |

The order reads like a normal loop: expression first, then `for`, then optional `if`.

## 💻 Code Example

```python
raw_names = ["  Ana ", "", "MATEO", "ana", "Li "]

clean_names = [name.strip().title() for name in raw_names if name.strip()]
unique_names = {name.strip().title() for name in raw_names if name.strip()}
name_lengths = {name: len(name) for name in clean_names}

print(clean_names)
print(unique_names)
print(name_lengths)
```

This is appropriate because each expression is short and the filtering rule is easy to see.

## 🧾 Realistic Example: Cleaning Product Tags

Imagine a store export contains inconsistent product tags. You need normalized tags for reports.

```python
BLOCKED_TAGS = {"internal", "draft", "delete"}


def normalize_tag(raw_tag: str) -> str:
    return raw_tag.strip().lower().replace(" ", "-")


def collect_public_tags(raw_tags: list[str]) -> set[str]:
    return {
        normalized
        for raw_tag in raw_tags
        if (normalized := normalize_tag(raw_tag))
        and normalized not in BLOCKED_TAGS
    }


tags = [" New Arrival ", "Internal", "summer sale", "", "SUMMER SALE"]
print(collect_public_tags(tags))
```

The assignment expression `:=` can help avoid normalizing twice, but use it carefully. If it makes a beginner pause too long, a normal loop may be clearer.

## 🧺 Generator Expressions

A generator expression looks like a list comprehension with parentheses. It does not build a full list immediately.

```python
def count_large_orders(order_totals: list[float], minimum: float) -> int:
    matching_orders = (total for total in order_totals if total >= minimum)
    return sum(1 for _ in matching_orders)
```

For a small list, either style is fine. For a large stream, a generator expression can avoid storing unnecessary values.

## 🔁 When A Loop Is Better

```python
def classify_rows(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    accepted: list[str] = []
    rejected: list[str] = []

    for row in rows:
        email = row.get("email", "").strip().lower()
        if "@" not in email:
            rejected.append(row.get("id", "unknown"))
            continue

        accepted.append(email)

    return accepted, rejected
```

This loop is better than a comprehension because it has two outputs, validation, a skip path, and readable names.

## ⚖️ Eager Or Lazy Choice

| Situation | Better Choice | Why |
|---|---|---|
| Need to display all results twice | List comprehension | Reusable collection |
| Need unique normalized values | Set comprehension | Deduplicates directly |
| Need lookup by ID | Dict comprehension | Fast access by key |
| Need to feed one pass into `sum()` or `any()` | Generator expression | Avoids extra list |
| Need logging or error handling per item | Normal loop | Clear control flow |

## 🔐 Safety And Reliability Lens

Comprehensions are still code, not magic. Do not hide validation or privacy-sensitive logic inside dense one-liners.

For external data:

- Strip text before checking emptiness.
- Normalize case intentionally.
- Preserve original values only when needed.
- Avoid exposing private values in dictionary keys used for logs.
- Prefer loops when rejected records need reasons.

## ⚠️ Common Mistakes

- Writing nested comprehensions that are harder to read than loops.
- Using a list comprehension only for side effects such as printing.
- Forgetting that a generator expression is consumed after one pass.
- Building a list before calling `any()`, `all()`, or `sum()` when a generator would work.
- Hiding exception-prone parsing inside a comprehension.
- Reusing the same variable name in confusing nested expressions.

## 💡 Reminder

Use a comprehension when one clear transformation creates one clear result.

## 🧼 Clean-Code Lens

- Keep the expression short.
- Name helper functions when cleanup logic has meaning.
- Use a normal loop for branching, logging, or multiple outputs.
- Use generator expressions for one-pass aggregation.
- Do not optimize into unreadability.
- Review comprehensions by reading the `for` and `if` clauses in order.

## 🧪 Practice Tasks

1. Convert a list of raw usernames into stripped lowercase usernames, skipping blanks.
2. Build a set of unique product categories from a list of category strings.
3. Build a dictionary mapping ticket ID to ticket priority from a list of small dictionaries.
4. Use a generator expression to count order totals greater than or equal to `100`.
5. Rewrite a too-dense comprehension as a normal loop with clear validation.

## ✅ Knowledge Check

1. When should you choose a list comprehension instead of a normal loop?
2. Why can a set comprehension be useful for tags or categories?
3. What is the main memory difference between a list comprehension and a generator expression?
4. Why should you avoid comprehensions for side effects?
5. What is one sign that a comprehension should become a normal loop?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: strip, lower, if non-empty, list result
END

TASK 2
BEGIN
  CONSIDER: set comprehension, normalize case, skip blanks
END

TASK 3
BEGIN
  CONSIDER: dict comprehension, id key, priority value
END

TASK 4
BEGIN
  CONSIDER: generator expression, sum count, threshold
END

TASK 5
BEGIN
  CONSIDER: named variables, if branches, rejected data
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: one clear result, deduplication, lazy one-pass stream, no side effects, too much branching
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: List Comprehensions](https://docs.python.org/3.14/tutorial/datastructures.html#list-comprehensions)
- [Python 3.14 Tutorial: Nested List Comprehensions](https://docs.python.org/3.14/tutorial/datastructures.html#nested-list-comprehensions)
- [Python 3.14 Expressions: Displays for lists, sets, and dictionaries](https://docs.python.org/3.14/reference/expressions.html#displays-for-lists-sets-and-dictionaries)
- [Python 3.14 Expressions: Generator expressions](https://docs.python.org/3.14/reference/expressions.html#generator-expressions)

## 🧭 Takeaways

- Comprehensions build collections from existing iterables.
- Generator expressions produce values lazily.
- Clear one-step transformations fit comprehensions well.
- Validation-heavy logic usually deserves a normal loop.
- Readability beats clever compactness.

