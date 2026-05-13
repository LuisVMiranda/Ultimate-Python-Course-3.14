# 04 - Memory Efficiency, Streaming, and tracemalloc

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain memory pressure in beginner-friendly language.
- Process records with generators instead of loading everything by default.
- Use `tracemalloc` to inspect allocation hot spots.
- Explain why `sys.getsizeof()` is not a complete memory audit.
- Keep streaming code readable, testable, and safe with external files.

## 🧠 Layman Explanation

Memory is the desk space your program uses while it works. If every paper, folder, and report is spread out at once, the desk fills quickly. Streaming is the habit of reading one paper, handling it, and moving on instead of dumping the whole filing cabinet onto the desk.

In Python, a list of one million rows can be useful, but it can also be wasteful when the program only needs one row at a time. A generator lets the program produce values lazily: one value now, the next value when needed.

> Mental model: streaming keeps the program's desk small even when the filing cabinet is large.

## 🌍 Why This Matters

Many real Python jobs involve files that are larger than the examples in tutorials:

- Sales exports with hundreds of thousands of rows.
- Log files from production systems.
- Inventory reports from multiple stores.
- Data cleanup scripts that run on a small virtual machine.
- CI jobs with memory limits.

A professional developer does not load every file into memory by habit. They ask whether the program needs random access to all rows or whether it can process rows one at a time.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Memory pressure | The program is using enough memory to become slow or unstable | Avoid unnecessary full-file lists |
| Streaming | Process values as they arrive | File iterators, generators, CSV readers |
| Allocation | Memory reserved for an object | `tracemalloc` can show where allocations come from |
| Peak memory | Highest memory used during a run | Useful for tools that process large files |
| Backpressure | A downstream step cannot keep up | Keep batches bounded and avoid unbounded queues |

## 🧾 Why `sys.getsizeof()` Is Limited

`sys.getsizeof()` reports the size of one object, not the full graph of objects it references. A list size does not include every string, dictionary, or dataclass instance inside it. That makes it useful for curiosity, but weak as a full memory investigation.

For allocation investigations, `tracemalloc` is usually a better teaching tool because it records where Python allocations happened while the program ran.

## 💻 Code Example: Stream CSV Rows Into a Summary

This example processes CSV text as an iterable of lines. In a real program, the same functions can read from an opened file object.

```python
from collections import defaultdict
from collections.abc import Iterable, Iterator
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import io
import tracemalloc


@dataclass(frozen=True, slots=True)
class SaleRow:
    product: str
    region: str
    quantity: int
    unit_price: Decimal


def parse_sales(lines: Iterable[str]) -> Iterator[SaleRow]:
    reader = csv.DictReader(lines)
    for line_number, row in enumerate(reader, start=2):
        try:
            product = row["product"].strip()
            region = row["region"].strip().casefold()
            quantity = int(row["quantity"])
            unit_price = Decimal(row["unit_price"])
        except (AttributeError, KeyError, ValueError, InvalidOperation) as exc:
            raise ValueError(f"Invalid sales row at line {line_number}") from exc

        if not product or not region or quantity < 0 or unit_price < Decimal("0"):
            raise ValueError(f"Invalid sales row at line {line_number}")

        yield SaleRow(product, region, quantity, unit_price)


def summarize_by_region(rows: Iterable[SaleRow]) -> dict[str, Decimal]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for row in rows:
        totals[row.region] += row.unit_price * row.quantity
    return dict(totals)


def measure_allocations(csv_text: str) -> None:
    tracemalloc.start()
    totals = summarize_by_region(parse_sales(io.StringIO(csv_text)))
    snapshot = tracemalloc.take_snapshot()
    tracemalloc.stop()

    print(totals)
    for statistic in snapshot.statistics("lineno")[:5]:
        print(statistic)


def demo() -> None:
    csv_text = """product,region,quantity,unit_price
Notebook,North,3,4.50
Pen Pack,South,10,1.25
Notebook,North,2,4.50
"""
    measure_allocations(csv_text)


if __name__ == "__main__":
    demo()
```

The parser yields one `SaleRow` at a time. The summarizer only keeps the totals it needs. That is more memory-friendly than building a giant list of every parsed row when the program only needs the final summary.

## 🧪 Correctness Check

```python
def test_summarize_by_region_streams_rows() -> None:
    csv_text = """product,region,quantity,unit_price
Notebook,North,3,4.50
Pen Pack,South,10,1.25
Notebook,North,2,4.50
"""

    result = summarize_by_region(parse_sales(io.StringIO(csv_text)))

    assert result["north"] == Decimal("22.50")
    assert result["south"] == Decimal("12.50")
```

This test checks behavior without asserting whether the implementation internally uses a generator, a list, or another iterable. The design still encourages streaming because the functions accept `Iterable` instead of requiring `list`.

## 🔐 Safety and Reliability Notes

Large-file code is also security-sensitive because input size can become an attack or stability problem.

- Validate rows as they are read.
- Avoid printing raw bad rows that may contain personal data.
- Set file-size or row-count expectations for production tools.
- Use clear errors with line numbers, not full private payloads.
- Close files promptly by using `with open(...)`.
- Avoid unbounded in-memory queues between pipeline stages.

## ⚠️ Common Mistakes

- Calling `list(reader)` before processing a file that could be large.
- Measuring only object headers with `sys.getsizeof()` and claiming total memory proof.
- Keeping every rejected row in memory instead of counting or sampling failures.
- Catching all exceptions and silently skipping bad data.
- Making a generator so clever that beginners cannot debug it.
- Forgetting that memory optimization must preserve validation and correctness.

## 💡 Reminder

Streaming is not about making code mysterious. It is about keeping only the data the next step needs.

## 🧼 Clean-Code Lens

- Accept `Iterable` when a function does not need random access.
- Return concrete summaries, not half-consumed iterators, when the caller needs final results.
- Keep parsing, validation, and summarizing in separate functions.
- Include line numbers in validation errors.
- Use `tracemalloc` snapshots as clues, not as the only proof.
- Prefer readable generators over nested one-line expressions.

## 🧪 Practice Tasks

1. Write a generator that parses inventory rows with `sku`, `warehouse`, and `quantity`.
2. Reject negative quantities with a line-numbered error.
3. Summarize total quantity by warehouse without storing every parsed row.
4. Use `tracemalloc.take_snapshot()` to print the top five allocation locations.
5. Write a short note explaining which data the program keeps in memory and why.

## ✅ Knowledge Check

1. Why can loading an entire CSV into a list be risky?
2. What does a generator give you that a prebuilt list does not?
3. Why is `sys.getsizeof()` not enough for a full memory audit?
4. What does `tracemalloc` help you inspect?
5. Why should validation errors avoid printing full raw rows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: csv.DictReader, dataclass, yield, Iterable input
END

TASK 2
BEGIN
  CONSIDER: line number, ValueError, no full private row output
END

TASK 3
BEGIN
  CONSIDER: defaultdict, one row at a time, final summary dict
END

TASK 4
BEGIN
  CONSIDER: tracemalloc.start, snapshot, statistics("lineno"), stop
END

TASK 5
BEGIN
  CONSIDER: current row, summary totals, rejected count, bounded state
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: memory pressure, lazy values, referenced objects, allocations, privacy
END
```

## 🔗 Resources

- [Python 3.14 `tracemalloc` documentation](https://docs.python.org/3.14/library/tracemalloc.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 iterator types documentation](https://docs.python.org/3.14/library/stdtypes.html#iterator-types)
- [Python 3.14 `sys.getsizeof()` documentation](https://docs.python.org/3.14/library/sys.html#sys.getsizeof)

## 🧭 Takeaways

- Streaming helps large-input programs stay stable.
- Generators are useful when values can be processed one at a time.
- `tracemalloc` points to Python allocation hot spots.
- `sys.getsizeof()` is not a full memory report.
- Memory-friendly code still needs validation, tests, and privacy care.
