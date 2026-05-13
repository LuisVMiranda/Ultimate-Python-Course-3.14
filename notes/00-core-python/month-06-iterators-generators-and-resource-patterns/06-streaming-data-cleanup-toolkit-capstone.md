# 06 - Streaming Data Cleanup Toolkit Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small streaming data cleanup project.
- Read and write files with safe context-manager boundaries.
- Parse, validate, filter, and normalize records one at a time.
- Track skipped records without exposing private data.
- Define tests and quality gates for a portfolio-ready cleanup toolkit.

## 🧠 Layman Explanation

A data cleanup toolkit is like a careful mailroom. It receives messy envelopes, checks which ones have enough information, fixes consistent formatting, rejects envelopes that cannot be delivered, and writes a clean outgoing batch.

The important professional skill is not making a huge tool. The skill is building a small pipeline where every step has a clear job, bad input is handled honestly, and resources are cleaned up safely.

> Mental model: a streaming cleanup tool turns messy records into trusted records without carrying the whole warehouse at once.

## 🌍 Why This Matters

Data cleanup appears in almost every Python job path:

- Backend imports.
- Operations scripts.
- Finance reconciliations.
- Data science preparation.
- Security log review.
- QA test fixtures.
- Customer support exports.

This capstone shows that the learner can combine iteration, generators, context managers, decorators, tests, and safety habits into a realistic tool.

## 📚 Project Scope

| Area | Required | Not Required Yet |
|---|---|---|
| Input | UTF-8 pipe-separated text file | Full CSV dialect detection |
| Parsing | SKU, name, category, price | Complex product catalog modeling |
| Cleanup | Trim text, normalize case, validate price | Fuzzy matching or AI cleanup |
| Streaming | Process records one at a time | Parallel processing |
| Output | Clean pipe-separated text file | Database writes |
| Reporting | Counts for accepted and skipped rows | Detailed rejected-row storage |
| Tests | Parser, iterator, writer, report, path guard | Full CI pipeline |
| Observability | Safe timing or count messages | Centralized monitoring |

## 🗂️ Suggested Project Layout

```text
stream_cleaner/
  cleaner.py
  models.py
  storage.py
  reporting.py
  app.py
  test_cleaner.py
  test_storage.py
  samples/
    products_raw.txt
  README.md
```

Keep the first version small enough that you can explain every file in an interview.

## 💻 Core Data Model

```python
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class ProductRecord:
    sku: str
    name: str
    category: str
    price: Decimal


@dataclass(frozen=True, slots=True)
class CleanupSummary:
    accepted_count: int
    skipped_count: int
```

The model is intentionally small. The capstone is about safe streaming and clean boundaries, not a large inventory system.

## 🧩 Parser And Normalizer

```python
from decimal import Decimal, InvalidOperation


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
        price=price.quantize(Decimal("0.01")),
    )
```

The parser returns `None` for rejected rows. A later version could return a richer result object with rejection reasons, but this first version keeps the pipeline beginner-friendly.

## 🔄 Streaming Valid Records

```python
def iter_valid_products(lines):
    for line in lines:
        record = parse_product_line(line)
        if record is not None:
            yield record
```

This function does not read files, write files, or print. That keeps it easy to test.

## 🧾 Formatting Clean Output

```python
def format_product(record: ProductRecord) -> str:
    return "|".join([
        record.sku,
        record.name,
        record.category,
        f"{record.price:.2f}",
    ])
```

Output formatting is separate from parsing so tests can check both directions.

## 🗃️ File Boundary

```python
from collections.abc import Iterable
from pathlib import Path


def clean_file(input_path: Path, output_path: Path) -> CleanupSummary:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path.name}")

    accepted_count = 0
    skipped_count = 0

    with input_path.open("r", encoding="utf-8") as source:
        with output_path.open("w", encoding="utf-8", newline="\n") as target:
            for line in source:
                record = parse_product_line(line)
                if record is None:
                    skipped_count += 1
                    continue

                target.write(f"{format_product(record)}\n")
                accepted_count += 1

    return CleanupSummary(
        accepted_count=accepted_count,
        skipped_count=skipped_count,
    )
```

The file boundary is where context managers matter. The parser and formatter remain pure.

## ⏱️ Optional Decorator For Timing

```python
from collections.abc import Callable
from functools import wraps
from time import perf_counter


def timed_command(function: Callable[..., object]) -> Callable[..., object]:
    @wraps(function)
    def wrapper(*args: object, **kwargs: object) -> object:
        started_at = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            elapsed_seconds = perf_counter() - started_at
            print(f"{function.__name__} completed in {elapsed_seconds:.3f}s")

    return wrapper
```

Use this only around a command-level function, not around the parser. Timing should not change cleanup rules.

## 🧪 Minimum Tests

```python
import unittest
from decimal import Decimal


class ParseProductLineTests(unittest.TestCase):
    def test_parses_valid_product_line(self) -> None:
        record = parse_product_line("p-100 | office chair | Furniture | 129.90")

        self.assertIsNotNone(record)
        assert record is not None
        self.assertEqual(record.sku, "P-100")
        self.assertEqual(record.category, "furniture")
        self.assertEqual(record.price, Decimal("129.90"))

    def test_rejects_invalid_price(self) -> None:
        record = parse_product_line("P-101 | Desk | furniture | no-price")

        self.assertIsNone(record)

    def test_rejects_missing_name(self) -> None:
        record = parse_product_line("P-102 | | furniture | 9.99")

        self.assertIsNone(record)
```

Add tests for output formatting, skipped counts, same-path rejection, missing input files, and temporary output files.

## 📊 Build Plan

| Step | Build | Prove It Works |
|---|---|---|
| 1 | `ProductRecord` and `CleanupSummary` | Construct simple records in tests |
| 2 | `parse_product_line()` | Valid row, missing field, invalid price, negative price |
| 3 | `format_product()` | Stable pipe-separated output |
| 4 | `iter_valid_products()` | Valid rows yielded, invalid rows skipped |
| 5 | `clean_file()` | Temporary input/output test |
| 6 | Optional `timed_command` decorator | Metadata preserved with `wraps()` |
| 7 | README | Explain run command, tests, privacy, and known limits |

## 🔐 Security, Privacy, And Correctness Requirements

| Requirement | Reason |
|---|---|
| Treat input files as untrusted | Vendor data and user exports can be malformed |
| Use explicit UTF-8 | Avoid platform-dependent text behavior |
| Keep input and output paths different | Prevent accidental data loss |
| Avoid logging raw rejected rows | Rows may contain private names or product details |
| Count skipped rows | Data quality problems should be visible |
| Use `Decimal` for prices | Avoid binary floating-point surprises |
| Keep parser pure | Easier tests and safer refactors |
| Use context managers | Files close even when errors happen |

## ⚠️ Common Mistakes

- Loading the whole input file into a list before processing.
- Writing cleaned output over the raw input file.
- Printing every rejected row to the console.
- Using `float` for price cleanup.
- Mixing parsing, file I/O, reporting, and timing in one function.
- Adding a decorator that changes return values without warning.
- Treating skipped rows as success without reporting counts.

## 💡 Reminder

A professional cleanup tool should be small, explainable, safe to run, and honest about rejected data.

## 🧼 Clean-Code Lens

- Keep data models in one small module.
- Keep parsing and formatting pure.
- Keep file I/O at the edge.
- Use generators for one-record-at-a-time flow.
- Use context managers for resources.
- Use decorators only for narrow command-level concerns.
- Write tests before expanding features.

## 🧪 Practice Tasks

1. Create the suggested project layout.
2. Implement the data models, parser, formatter, and valid-record iterator.
3. Implement `clean_file()` with same-path and missing-file guards.
4. Add tests for valid rows, invalid rows, skipped counts, and output formatting.
5. Add a README section explaining privacy rules and known limits.
6. Add the optional timing decorator only after the core behavior is tested.

## ✅ Knowledge Check

1. Why should the parser be separate from file reading?
2. Why is streaming useful for cleanup tools?
3. Why should skipped rows be counted but not printed raw?
4. What does the same-path guard prevent?
5. Where is the safest place to apply the timing decorator?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: modules, tests, samples, README
END

TASK 2
BEGIN
  CONSIDER: dataclass records, Decimal price, parser None policy, format output
END

TASK 3
BEGIN
  CONSIDER: Path, resolve, is_file, with open, utf-8
END

TASK 4
BEGIN
  CONSIDER: unittest, temporary files, accepted count, skipped count
END

TASK 5
BEGIN
  CONSIDER: untrusted data, no raw rejected rows, sample data only
END

TASK 6
BEGIN
  CONSIDER: command-level wrapper, wraps, no behavior change
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pure tests, memory, privacy, data loss prevention, command boundary
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Generators](https://docs.python.org/3.14/tutorial/classes.html#generators)
- [Python 3.14 Reference: The `with` statement](https://docs.python.org/3.14/reference/compound_stmts.html#the-with-statement)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `functools.wraps()` documentation](https://docs.python.org/3.14/library/functools.html#functools.wraps)

## 🧭 Takeaways

- Streaming cleanup tools process records one at a time.
- Pure parsing and formatting functions are easy to test.
- File I/O belongs at the edge and should use context managers.
- Skipped records need counts, not careless raw logging.
- A strong capstone is small, tested, safe, and easy to explain.

