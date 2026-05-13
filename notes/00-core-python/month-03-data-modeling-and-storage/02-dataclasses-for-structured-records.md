# 02 - Dataclasses For Structured Records

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a dataclass does.
- Create dataclasses for contact and invoice records.
- Use `frozen=True`, `slots=True`, and `field(default_factory=...)` thoughtfully.
- Avoid mutable-default bugs.
- Keep business calculations close to the data they describe.

## 🧠 Layman Explanation

A dataclass is a neat form your data can fill in.

Instead of passing around a loose dictionary and hoping every key is spelled correctly, a dataclass gives the record a name and a predictable set of fields. Python then writes common setup code for you, such as the initializer and readable representation.

> Mental model: a dataclass is a named record with less boilerplate and more structure than a plain dictionary.

## 🌍 Why This Matters

In real projects, records move through many functions. A loose dictionary can silently carry misspelled keys, missing fields, and unexpected values. Dataclasses make the shape visible.

They are useful for:

- Contact records in a CLI app.
- Invoice lines in a billing tool.
- Configuration values loaded from JSON.
- Test fixtures with readable expected values.
- Return values that need names instead of mysterious tuples.

## 📚 Dataclass Feature Map

| Feature | Meaning | Beginner Use |
|---|---|---|
| `@dataclass` | Generates common methods | Avoid repetitive `__init__` code |
| Type annotations | Name each field and intended type | Make the record readable |
| `frozen=True` | Blocks normal field reassignment | Protect value-like records |
| `slots=True` | Avoids per-instance `__dict__` | Keeps simple records lighter |
| `field(default_factory=...)` | Creates a fresh default per instance | Avoid shared mutable defaults |

## 💻 A Contact Dataclass

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Contact:
    contact_id: str
    name: str
    email: str
    company: str = ""


def format_contact(contact: Contact) -> str:
    company = f" at {contact.company}" if contact.company else ""
    return f"{contact.contact_id}: {contact.name} <{contact.email}>{company}"


contact = Contact(
    contact_id="C-1001",
    name="Ada Lovelace",
    email="ada@example.com",
    company="Analytical Engines Ltd",
)

print(format_contact(contact))
```

This example is clearer than a dictionary because the expected fields are visible at the class definition.

## 🧾 Invoice Lines With `Decimal`

Invoice-like values should avoid binary floating-point surprises. Use `Decimal` for money-like arithmetic:

```python
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class InvoiceLine:
    description: str
    quantity: int
    unit_price: Decimal

    def total(self) -> Decimal:
        return self.unit_price * self.quantity


line = InvoiceLine(
    description="Python mentoring session",
    quantity=2,
    unit_price=Decimal("75.00"),
)

print(line.total())
```

The method belongs here because the calculation is directly about one invoice line.

## ⚠️ Mutable Defaults

This is a common bug:

```python
# Do not use this shape.
@dataclass
class BadInvoice:
    invoice_id: str
    lines: list[InvoiceLine] = []
```

That list would be shared in a way beginners do not expect. Use `default_factory` when a dataclass needs a fresh list:

```python
from dataclasses import dataclass, field


@dataclass(slots=True)
class InvoiceDraft:
    invoice_id: str
    lines: list[InvoiceLine] = field(default_factory=list)

    def add_line(self, line: InvoiceLine) -> None:
        self.lines.append(line)
```

If you want a more value-like invoice, store lines as a tuple and return a new invoice when adding a line. That style becomes useful as programs grow.

## 🔐 Reliability Notes

Dataclasses improve structure, but they do not automatically validate values.

| Assumption | Reality | Safer Habit |
|---|---|---|
| `quantity: int` rejects strings | Type hints are not runtime validation | Validate at input boundaries |
| `frozen=True` makes data secure | It only blocks normal reassignment | Still protect files and secrets |
| `repr` is always safe | It may reveal private fields | Avoid logging full records blindly |
| A dataclass fits every problem | Some data needs behavior-rich classes | Choose the simplest clear model |

## 🎓 Degree-Level Extension: Value Objects and Invariant Ownership

A dataclass can be more than a neat container. It can be a **value object**: a small object whose meaning comes from its fields and whose rules are enforced at creation.

| Design Choice | When It Helps | Tradeoff |
|---|---|---|
| `frozen=True` | Records should not mutate after creation | Updates require creating a new object |
| `slots=True` | Many records use the same fixed fields | Less flexible for ad-hoc attributes |
| `__post_init__` | Construction needs validation | Too much logic can make the class heavy |
| `Decimal` fields | Values represent money-like quantities | Must parse from strings carefully |
| Custom methods | Behavior belongs with the value | Too many methods can blur responsibilities |

### Invariant Example

```python
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class InvoiceLine:
    description: str
    quantity: int
    unit_price: Decimal

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValueError("description is required")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.unit_price < Decimal("0"):
            raise ValueError("unit_price cannot be negative")

    def line_total(self) -> Decimal:
        return self.quantity * self.unit_price
```

This class owns the rules that make an invoice line meaningful. Other code should not need to remember the same checks everywhere.

### Design Review Questions

- Which rules belong inside the dataclass?
- Which parsing rules belong outside before construction?
- Should the object be mutable or frozen?
- Could a plain dictionary still be clearer at this stage?
- Would this object be safe to print in a traceback or log?

## ⚠️ Common Mistakes

- Treating a dataclass as automatic validation.
- Using a mutable list as a direct default value.
- Putting menu prompts, file reads, and display formatting inside every model.
- Using `Decimal(19.99)` instead of `Decimal("19.99")`.
- Adding many methods before the record shape is stable.
- Logging full dataclass values when they may contain private contact data.

## 💡 Reminder

Dataclasses describe shape. Validation still protects the boundary.

## 🧼 Clean-Code Lens

- Use dataclasses when a record has a stable set of fields.
- Keep fields in a logical order: identifier first, then required values, then optional values.
- Prefer `Decimal("12.50")` over `Decimal(12.50)` for money-like values.
- Use `field(default_factory=list)` for mutable defaults.
- Keep methods small and directly related to the record.
- Avoid adding file reading, user input, or printing methods to every model.

## 🧪 Advanced Practice Lab

Refactor a dictionary-based invoice line into a dataclass and write a short design defense.

| Decision | Question To Answer |
|---|---|
| Frozen or mutable | Should invoice lines change after creation, or should edits create a new line? |
| Validation location | Which checks belong in `__post_init__`, and which belong in CSV parsing? |
| Representation | Would `repr(line)` expose anything private or confusing? |
| Method ownership | Should `line_total()` live on the dataclass or in a separate service? |
| Test evidence | Which invalid inputs prove the invariant is protected? |

The goal is not to make every record a dataclass. The goal is to recognize when the shape is stable enough that a named value object improves correctness and readability.

## 🧪 Practice Tasks

1. Create a `Contact` dataclass with `contact_id`, `name`, `email`, and `company`.
2. Create an `InvoiceLine` dataclass with `description`, `quantity`, and `unit_price`.
3. Add a `total()` method to `InvoiceLine`.
4. Create an `InvoiceDraft` dataclass with a fresh list of lines per invoice.
5. Write a short explanation of why `Decimal("19.99")` is safer than `19.99` for invoice examples.

## ✅ Knowledge Check

1. What code does `@dataclass` save you from writing manually?
2. Why are dataclasses clearer than loose dictionaries for stable records?
3. What bug does `field(default_factory=list)` avoid?
4. Why does `quantity: int` not fully validate user input?
5. When might `frozen=True` be useful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass decorator, field names, optional company default
END

TASK 2
BEGIN
  CONSIDER: Decimal import, quantity integer, readable names
END

TASK 3
BEGIN
  CONSIDER: unit_price times quantity, Decimal result
END

TASK 4
BEGIN
  CONSIDER: field default_factory, add_line method, no shared list
END

TASK 5
BEGIN
  CONSIDER: exact decimal text, binary float surprise, financial correctness
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: init repr equality, visible shape, shared mutable default, hints vs validation, value record
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts to move beyond syntax:

1. When does `frozen=True` improve correctness, and when does it make normal editing awkward?
2. Should `InvoiceLine` parse raw CSV strings itself, or should parsing happen before construction?
3. What information might leak if dataclass objects appear in logs or tracebacks?
4. Which behavior belongs as a dataclass method, and which behavior belongs in a service function?
5. How would you test that a dataclass invariant cannot be bypassed through normal construction?

A strong discussion separates raw input parsing from trusted value objects and explains why convenience should not defeat model rules.

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)

## 🧭 Takeaways

- Dataclasses give stable records a clear Python shape.
- Type annotations make fields readable, but validation is still needed.
- `default_factory` prevents shared mutable-default bugs.
- Use `Decimal` for invoice-like money values.
- Keep models focused on data and close calculations.
