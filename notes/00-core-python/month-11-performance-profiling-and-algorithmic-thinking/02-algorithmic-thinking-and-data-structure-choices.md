# 02 - Algorithmic Thinking and Data-Structure Choices

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain algorithmic thinking without heavy math.
- Recognize common input-growth patterns.
- Choose lists, dictionaries, sets, tuples, and deques intentionally.
- Replace a repeated search with an index.
- Discuss tradeoffs between speed, memory, readability, and correctness.

## 🧠 Layman Explanation

An algorithm is a recipe for solving a problem. Algorithmic thinking means asking how that recipe behaves when the kitchen gets busy. A method that feels fine for 10 orders may collapse at 100,000 orders.

Imagine checking whether every customer order has a known product. If you look through the entire product catalog for every order, work repeats again and again. If you first create a dictionary from product ID to product record, each order can look up its product directly.

> Mental model: the best loop is often the one you avoid repeating.

## 🌍 Why This Matters

Many slow beginner programs are not slow because Python is slow. They are slow because the program repeats avoidable work:

- Scanning a list inside another loop.
- Re-sorting data after every insert.
- Checking membership in a list instead of a set.
- Building huge intermediate lists when a stream would work.
- Using global mutable state that blocks safe refactoring.

Professional developers do not need to memorize every complexity label at first. They need to recognize when input growth changes the shape of the work.

## 📚 Concept Walkthrough

| Pattern | Plain Meaning | Common Python Shape |
|---|---|---|
| Constant-ish lookup | One direct lookup regardless of list size | `dict[key]`, `key in set_value` |
| Linear scan | Check items one by one | `for item in values` |
| Nested scan | For each item, scan another collection | `for order in orders: for product in products:` |
| Sorting | Put values in order before processing | `sorted(values)` |
| Streaming | Process one item at a time | generator functions and file iterators |

## 📦 Container Choice Table

| Container | Good For | Be Careful With |
|---|---|---|
| `list` | Ordered sequences, appending, iteration | Repeated membership checks on large data |
| `dict` | Lookup by stable key | Keys must be hashable and meaningful |
| `set` | Fast membership and uniqueness | No stable display order contract for teaching logic |
| `tuple` | Fixed grouped values | Do not hide unclear positions in long tuples |
| `deque` | Efficient queue-like appends and pops at both ends | Random indexing is not the main use |

## 💻 Code Example: Replace a Nested Search With an Index

The slow version below scans every product for every order.

```python
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Product:
    sku: str
    name: str
    unit_price: Decimal


@dataclass(frozen=True, slots=True)
class OrderLine:
    sku: str
    quantity: int


def total_with_nested_search(
    products: list[Product],
    order_lines: list[OrderLine],
) -> Decimal:
    total = Decimal("0.00")
    for line in order_lines:
        for product in products:
            if product.sku == line.sku:
                total += product.unit_price * line.quantity
                break
        else:
            raise ValueError(f"Unknown SKU: {line.sku}")
    return total
```

The improved version creates a dictionary once, then reuses it.

```python
def build_product_index(products: list[Product]) -> dict[str, Product]:
    index: dict[str, Product] = {}
    for product in products:
        if product.sku in index:
            raise ValueError(f"Duplicate SKU: {product.sku}")
        index[product.sku] = product
    return index


def total_with_index(
    products: list[Product],
    order_lines: list[OrderLine],
) -> Decimal:
    product_by_sku = build_product_index(products)
    total = Decimal("0.00")

    for line in order_lines:
        try:
            product = product_by_sku[line.sku]
        except KeyError as exc:
            raise ValueError(f"Unknown SKU: {line.sku}") from exc
        total += product.unit_price * line.quantity

    return total
```

Both versions can return the same answer. The second version usually scales better because it avoids repeating the product scan for every order line.

## 🧪 Correctness Check

```python
def test_total_with_index() -> None:
    products = [
        Product("A100", "Notebook", Decimal("4.50")),
        Product("B200", "Pen Pack", Decimal("2.25")),
    ]
    order_lines = [OrderLine("A100", 2), OrderLine("B200", 3)]

    assert total_with_index(products, order_lines) == Decimal("15.75")
```

The test does not care whether the implementation uses nested loops or a dictionary internally. That is intentional. Tests should protect behavior so implementation can improve.

## 🔐 Safety and Data Integrity Notes

Choosing a faster data structure can also improve correctness:

- A dictionary index can detect duplicate keys early.
- A set can make allowlist checks clear.
- A dataclass can make record shape explicit.
- `Decimal` can avoid float surprises in money-like examples.

But faster structures can also hide mistakes if keys are chosen poorly. A product index by name may break when two products share the same name. Pick keys that are stable, unique, and documented.

## ⚠️ Common Mistakes

- Saying "dictionaries are always better" instead of matching the job.
- Building an index inside the loop instead of once before the loop.
- Using display names as keys when IDs are available.
- Ignoring duplicate keys when building a lookup table.
- Replacing clear code with clever code without measuring.
- Treating Big O labels as a substitute for real benchmarks.

## 💡 Reminder

A better algorithm often beats a micro-optimization because it reduces the amount of work, not just the cost of each line.

## 🧼 Clean-Code Lens

- Name indexes by key, such as `product_by_sku`.
- Validate duplicates when building an index.
- Keep lookup-building in a small function.
- Use tests that describe business behavior.
- Measure after the data-structure change.
- Document why the chosen key is safe.

## 🧪 Practice Tasks

1. Create a `Customer` dataclass with `customer_id`, `email`, and `region`.
2. Write `build_customer_index()` keyed by `customer_id`.
3. Reject duplicate customer IDs with a clear exception.
4. Write a function that checks whether every invoice has a known customer.
5. Compare the indexed approach to a nested-loop approach using a small generated dataset.

## ✅ Knowledge Check

1. Why can a nested loop become a scaling problem?
2. When is a `set` a better choice than a `list`?
3. Why should an index be built outside the repeated loop?
4. What makes a good dictionary key in professional code?
5. Why should tests avoid depending on the exact internal data structure?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass, frozen, slots, stable fields
END

TASK 2
BEGIN
  CONSIDER: dict[str, Customer], customer_id key, clear name
END

TASK 3
BEGIN
  CONSIDER: duplicate detection, ValueError, message without private data
END

TASK 4
BEGIN
  CONSIDER: invoice customer_id, lookup, missing IDs
END

TASK 5
BEGIN
  CONSIDER: baseline, index once, generated input size, repeated timing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: repeated work, membership, lookup table, stable unique key, behavior tests
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Algorithmic thinking asks how work grows as input grows.
- Repeated scans are a common beginner bottleneck.
- Dictionaries and sets are powerful when keys and membership rules are clear.
- Correctness tests let you improve internals confidently.
- A professional optimization includes both measurement and explanation.

