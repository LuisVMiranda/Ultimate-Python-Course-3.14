# 02 - Values, Variables, and Types

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain values, variables, and types in plain language.
- Store and reuse information with clear variable names.
- Use common Python types: `str`, `int`, `float`, `bool`, and `None`.
- Convert text from users, files, and forms safely.
- Choose beginner-friendly types while recognizing precision and domain risks.
- Build and review a small receipt summary that keeps input, calculation, and output separate.

## 🧠 Layman Explanation

A value is a piece of information. A variable is a name you attach to that information so you can use it later.

Imagine a kitchen with labels on ingredients:

- `flour` points to flour.
- `sugar` points to sugar.
- `total_price` points to a calculated amount.

The label is not the ingredient. The label helps you find and reuse the ingredient.

> Mental model: a variable is a name tag for a value, not a box that permanently owns the value.

When Python sees this line:

```python
study_minutes = 45
```

it creates an integer value, then binds the name `study_minutes` to that value. Later, the same name can point to a new value:

```python
study_minutes = 45
study_minutes = study_minutes + 15

print(study_minutes)
```

That does not change the original number `45`. It calculates a new number, then points the name `study_minutes` at the new result.

## 🌍 Why This Matters

Real programs constantly remember and transform information:

- A web app stores a user name.
- A finance script stores transaction amounts.
- A game stores player health.
- A data tool stores column totals.
- An automation script stores file paths.

If variables and types are confusing, every later topic becomes harder. If a program treats text like a number, money like an approximate measurement, or a missing value like a real value, bugs can look random even when Python is behaving consistently.

Professional developers ask three questions about every value:

| Question | Beginner Version | Professional Habit |
|---|---|---|
| What is it? | Is this text, a number, yes/no, or missing? | Check the type and domain meaning. |
| Where did it come from? | Did I write it, or did a user/file/API provide it? | Convert and validate at the boundary. |
| What does it mean? | Is `30` dollars, minutes, rows, or percent? | Include units and meaning in names. |

## 📚 Common Python Types

Python values have types. A type tells Python what operations make sense.

| Type | Example | Use | Common Mistake |
|---|---|---|---|
| `str` | `"Ada"` | Text | Treating `"5"` like the number `5`. |
| `int` | `42` | Whole numbers | Using it when a fraction is required. |
| `float` | `19.99` | Approximate decimal numbers | Using it for serious money calculations. |
| `bool` | `True` | Yes/no logic | Naming it so the meaning is unclear. |
| `None` | `None` | No value yet | Confusing missing with zero or empty text. |

You can ask Python for the type of a value while learning:

```python
print(type("Ada"))
print(type(42))
print(type(19.99))
print(type(True))
print(type(None))
```

Use `type()` as a learning and debugging tool. In normal application code, clear names and validation usually matter more than printing the type everywhere.

## 💻 A Small Receipt Program

Start with values you control:

```python
customer_name = "Maya"
item_name = "Notebook"
quantity = 3
unit_price = 4.50
is_member = True

subtotal = quantity * unit_price
discount_rate = 0.10 if is_member else 0.0
total = subtotal * (1 - discount_rate)

print(f"Customer: {customer_name}")
print(f"Item: {item_name}")
print(f"Quantity: {quantity}")
print(f"Total: ${total:.2f}")
```

This program does more than print text. It stores facts, calculates a total, and formats output for a human.

Look at the names:

| Name | Why It Helps |
|---|---|
| `customer_name` | Shows the value is text about a customer. |
| `quantity` | Shows the value is a count. |
| `unit_price` | Shows the price is for one item. |
| `discount_rate` | Shows the value is a rate, not a dollar amount. |
| `is_member` | Shows the value should be `True` or `False`. |

## 🔄 Type Conversion At Program Boundaries

Values coming from users, files, forms, and websites often arrive as text. You convert them before doing math.

```python
quantity_text = "3"
price_text = "4.50"

quantity = int(quantity_text)
price = float(price_text)

print(quantity * price)
```

⚠️ `int("three")` fails because Python cannot guess which number the word should become.

The place where outside data enters your program is called a boundary. Beginner programs usually have boundaries like:

- `input()` from a terminal.
- Text read from a file.
- A row read from a CSV file.
- A value copied from a form.

Convert near the boundary so the rest of the program can work with meaningful values.

```python
def parse_quantity(raw_quantity: str) -> int:
    cleaned = raw_quantity.strip()

    if cleaned == "":
        raise ValueError("quantity is required")

    quantity = int(cleaned)

    if quantity <= 0:
        raise ValueError("quantity must be greater than zero")

    return quantity


print(parse_quantity("3"))
```

This function does three useful things:

| Step | Purpose |
|---|---|
| `.strip()` | Removes extra spaces from user-like text. |
| `int(cleaned)` | Converts text to a whole number. |
| `quantity <= 0` check | Rejects values that do not make sense for a purchase. |

The function raises `ValueError` for bad input. That is not a failure of Python. It is your program saying, "This value cannot safely become a valid quantity."

## 🧾 Safer Receipt Calculation

The first receipt program mixed stored values, calculation, and display. That is fine for a first example, but the next version separates the work into small pieces.

```python
def parse_quantity(raw_quantity: str) -> int:
    cleaned = raw_quantity.strip()

    if cleaned == "":
        raise ValueError("quantity is required")

    quantity = int(cleaned)

    if quantity <= 0:
        raise ValueError("quantity must be greater than zero")

    return quantity


def calculate_total(quantity: int, unit_price: float, is_member: bool) -> float:
    discount_rate = 0.10 if is_member else 0.0
    subtotal = quantity * unit_price
    return subtotal * (1 - discount_rate)


def format_receipt(customer_name: str, item_name: str, quantity: int, total: float) -> str:
    return (
        f"Customer: {customer_name}\n"
        f"Item: {item_name}\n"
        f"Quantity: {quantity}\n"
        f"Total: ${total:.2f}"
    )


quantity = parse_quantity("3")
total = calculate_total(quantity, 4.50, True)
receipt = format_receipt("Maya", "Notebook", quantity, total)

print(receipt)
```

This version is still beginner-friendly, but it teaches a professional habit:

> Keep conversion, calculation, and presentation separate so each part can be checked on its own.

## 🧪 Quick Behavior Checks

You do not need a full testing framework yet to check small behavior. You can use `assert` while practicing:

```python
assert parse_quantity("3") == 3
assert parse_quantity(" 7 ") == 7
assert calculate_total(2, 10.00, False) == 20.00
assert calculate_total(2, 10.00, True) == 18.00
```

`assert` means "this should be true." If it is false, Python raises an error. Later lessons will replace these small practice checks with `unittest`, but the habit starts here: check behavior with evidence.

## 🧭 Naming Rules And Habits

Python has rules for variable names:

- Use letters, numbers, and underscores.
- Do not start with a number.
- Do not use spaces.
- Do not use Python keywords such as `if`, `for`, `class`, or `return`.
- Names are case-sensitive: `total` and `Total` are different names.

Professional names also communicate meaning.

| Good Name | Weak Name | Why |
|---|---|---|
| `unit_price` | `x` | Describes purpose. |
| `customer_name` | `name1` | More specific. |
| `is_active` | `active` | Signals a boolean. |
| `total_seconds` | `total` | Includes the unit. |
| `raw_quantity` | `quantity_string` | Shows the value is untrusted text. |
| `quantity` | `q` | Shows the converted business value. |

Use names like `raw_...` for text that still needs conversion. Use names without `raw_` after the value has been validated.

## ⚖️ Truth, Falsehood, And `None`

Booleans should answer a yes/no question:

```python
is_member = True
has_discount = False
```

Names like `member` or `discount` can be vague. Names like `is_member` and `has_discount` make conditions easier to read:

```python
if is_member:
    print("Member discount applies.")
```

`None` means "no value here." It is different from `0`, `False`, and `""`.

```python
middle_name = None
task_count = 0
is_complete = False
note = ""
```

| Value | Meaning |
|---|---|
| `None` | Missing, unknown, or not loaded yet. |
| `0` | A real number with value zero. |
| `False` | A real no/false state. |
| `""` | Real text that happens to be empty. |

Do not use `None` as a shortcut for every negative idea. Use it when absence is the clearest meaning.

## 🎓 Degree-Level Extension: Boundaries, Precision, and Meaning

Values are not just "data." They are claims about the world. A professional program must preserve the meaning of those claims.

| Raw Value | Possible Meaning | Risk If Meaning Is Lost |
|---|---|---|
| `"42"` | Text from a form | Math fails or concatenates as text. |
| `42` | Count, age, minutes, or dollars | Units become ambiguous. |
| `4.50` | Approximate decimal number | Rounding surprises in money-like work. |
| `True` | A confirmed yes/no state | Confusing names can invert logic. |
| `None` | Missing, unknown, or not-yet-loaded | Program may treat absence as a real value. |

Two values can look similar but mean different things. `30` could mean thirty seconds, thirty minutes, thirty dollars, thirty rows, or thirty percent. This is why professional names include units when the unit matters.

### Precision Case Study

The receipt examples use `float` because they are beginner-friendly introductions. That is acceptable for learning arithmetic, but serious money calculations require stricter precision.

```python
from decimal import Decimal

quantity = 3
unit_price = Decimal("4.50")
subtotal = quantity * unit_price

print(f"Subtotal: ${subtotal:.2f}")
```

`Decimal("4.50")` is intentionally built from text. Avoid starting with a `float` such as `Decimal(4.50)` when exact decimal meaning matters, because the approximate float value already exists before `Decimal` receives it.

The important habit is not "always use the most advanced type." The habit is choosing a type that matches the risk of the domain.

### Text Is Not Just "Words"

Text can contain:

- Extra spaces.
- Different capitalization.
- Digits that still behave like text.
- Newline characters.
- Private information.

That means text should often be cleaned or validated before it becomes part of a calculation, filename, report, or log message.

```python
raw_name = "  Maya  "
customer_name = raw_name.strip()

if customer_name == "":
    raise ValueError("customer name is required")

print(customer_name)
```

Do not log private user input while debugging. In beginner examples, use fictional names and fictional data.

### Design Review Questions

Before accepting a variable name or type in a real project, ask:

- Does the name reveal the unit?
- Does the name reveal whether the value is raw or validated?
- Does the type match the risk of the domain?
- Was outside input converted near the boundary?
- Is `None` being used for true absence, not as a vague failure bucket?
- Would a teammate understand this value without asking you?

## 🧼 Clean-Code Lens

- Use names that explain intent.
- Keep units in names when they matter: `minutes`, `meters`, `usd`, `cents`.
- Avoid changing a variable to a completely different meaning.
- Convert data near the boundary where it enters the program.
- Keep raw text and validated values separate.
- Prefer clear formatting over clever one-liners.
- Use `Decimal` for serious money-like calculations.
- Keep private data out of examples, debug output, and logs.

## ⚠️ Common Mistakes

- Adding text numbers: `"2" + "3"` becomes `"23"`, not `5`.
- Trusting `input()` text without converting and validating it.
- Using unclear names: `a`, `b`, `temp`, `data`.
- Reusing one variable for unrelated meanings, such as `value` first meaning a name and later meaning a total.
- Mixing money and `float` in serious finance code. Later, use `decimal.Decimal`.
- Treating `None`, `0`, `False`, and `""` as if they always mean the same thing.
- Forgetting that `True`, `False`, and `None` start with capital letters.

## 💡 Reminder

When data comes from outside your program, assume it starts as text until you intentionally convert, validate, and name it.

## 🧪 Practice Tasks

1. Write a profile card program that stores a name, city, favorite language, and weekly study hours.
2. Write a unit conversion program that converts minutes into hours and remaining minutes.
3. Write a simple shopping total program with item name, quantity, unit price, and discount rate.
4. Modify the receipt example so members get 15% off only when the subtotal is at least 20.
5. Write `parse_study_minutes(raw_minutes)` that trims text, converts it to an integer, and rejects negative values.
6. Write `format_profile(name, city, weekly_hours)` so it returns display text instead of printing directly.
7. Create three example values that should use `None`, `0`, and `False`, then explain why they are different.
8. Rewrite a weak variable-name list such as `x`, `y`, `z`, and `flag` into names that reveal units and meaning.

## ✅ Knowledge Check

1. What is the difference between a value and a variable?
2. Why does `"5"` behave differently from `5`?
3. Why should text from `input()` be converted near the program boundary?
4. What kind of name is better for a boolean variable?
5. Why should serious money calculations eventually use `Decimal` instead of ordinary `float` values?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: str values, int or float study hours, clear print output
END

TASK 2
BEGIN
  CONSIDER: integer division, remainder, units in variable names
END

TASK 3
BEGIN
  CONSIDER: quantity, unit_price, subtotal, discount_rate, final_total
END

TASK 4
BEGIN
  CONSIDER: if condition, membership, subtotal threshold, adjusted discount
END

TASK 5
BEGIN
  CONSIDER: strip text, int conversion, ValueError, negative boundary
END

TASK 6
BEGIN
  CONSIDER: display text, no direct input, no direct print, clear fields
END

TASK 7
BEGIN
  CONSIDER: missing value, real zero count, real false state
END

TASK 8
BEGIN
  CONSIDER: units, domain meaning, boolean prefix, raw vs validated
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: label vs data, text vs number, boundary conversion, is_/has_ prefix, decimal precision
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Numbers](https://docs.python.org/3.14/tutorial/introduction.html#numbers)
- [Python 3.14 Tutorial: Text](https://docs.python.org/3.14/tutorial/introduction.html#text)
- [Python 3.14 Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Python 3.14 Built-in Functions: `input()`](https://docs.python.org/3.14/library/functions.html#input)
- [Python 3.14 `decimal` module](https://docs.python.org/3.14/library/decimal.html)
- [PEP 8: Naming Conventions](https://peps.python.org/pep-0008/#naming-conventions)

## 🧭 Takeaways

- Values are information; variables are names for information.
- Types determine what operations make sense.
- Most external input starts as text.
- Clear names preserve units, meaning, and trust boundaries.
- `None`, `0`, `False`, and `""` communicate different ideas.
- Professional code cares about boundaries, precision, privacy, and evidence.
