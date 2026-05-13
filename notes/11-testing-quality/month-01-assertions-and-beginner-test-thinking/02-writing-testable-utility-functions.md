# Writing Testable Utility Functions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why small utility functions are easier to test.
- Separate calculation from printing and input.
- Write functions with clear arguments and return values.
- Add assertion checks for normal behavior.
- Recognize code that is hard to test because it mixes responsibilities.

## 🧠 Layman Explanation

Testing is easier when a function behaves like a kitchen measuring cup: you put something in, and you get something predictable out. If the function also asks the user questions, prints reports, changes files, and calculates totals, testing becomes messy because one function is doing too many jobs.

A utility function is a small helper that performs one clear task. Good utility functions are excellent beginner testing practice because their inputs and outputs are visible.

> Key mental model: a testable function has a clear doorway in and a clear doorway out.

## 🌍 Why This Matters

Many real jobs involve small helpers: formatting customer labels, normalizing codes, calculating totals, filtering records, or validating fields. If these helpers are pure and predictable, they can be tested without opening a database, a browser, a GUI, or a network connection.

| Design Choice | Hard To Test | Easier To Test |
|---|---|---|
| Input | Calls `input()` inside calculation | Receives arguments |
| Output | Prints only | Returns a value |
| Side effects | Writes files immediately | Lets another layer write files |
| Responsibility | Parses, calculates, and displays | One function does one job |

## 📚 Concept Walkthrough

A pure function is a function whose result depends only on its arguments and does not change outside state. Not every real program is pure, but beginner tests become much clearer when the core logic is pure.

| Idea | Meaning | Practical Use |
|---|---|---|
| Argument | Value passed into a function | `subtotal`, `quantity`, `code` |
| Return value | Value the function gives back | formatted text or calculated number |
| Side effect | Change outside the function | printing, saving, sending |
| Pure core | Logic without side effects | easy assertion checks |
| Shell | Input/output wrapper around the core | CLI, GUI, file, or web layer |

## 💻 Code Example: Ticket Label Helpers

Save this as `ticket_helpers.py`.

```python
def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    return cleaned


def build_ticket_label(raw_code: str, priority: str) -> str:
    code = normalize_ticket_code(raw_code)
    clean_priority = priority.strip().title()
    if clean_priority not in {"Low", "Normal", "High"}:
        raise ValueError("priority must be Low, Normal, or High")
    return f"{code} [{clean_priority}]"


def run_checks() -> None:
    assert normalize_ticket_code(" ab 123 ") == "AB-123"
    assert build_ticket_label("help 7", "high") == "HELP-7 [High]"
    assert build_ticket_label("desk", " normal ") == "DESK [Normal]"


if __name__ == "__main__":
    run_checks()
    print("Ticket helper checks passed.")
```

The code does not call `input()` or write files. A later interface can do those things, but the core rules stay easy to check.

## ⚠️ Common Mistakes

- Hiding important work inside `print()` calls.
- Asking for input inside the function being tested.
- Returning different types for similar situations.
- Using vague names such as `process()` for specific rules.
- Testing the wrapper while leaving the core rule untested.

## 💡 Reminder

Before testing a function, ask: "Can I call it with arguments and compare the return value?"

## 🧼 Clean-Code Lens

- Let one function normalize one kind of data.
- Return values instead of printing from core helpers.
- Validate arguments with clear exceptions.
- Keep allowed values close to the rule that uses them.
- Make wrappers thin and keep business rules in testable helpers.

## 🧪 Practice Tasks

1. Write `format_customer_initials(first_name, last_name)` as a pure function.
2. Add assertions for extra spaces and lowercase names.
3. Raise `ValueError` when either name is blank.
4. Refactor one print-heavy helper into a return-value helper.
5. Explain which part should be tested first: the pure helper or the wrapper.

## ✅ Knowledge Check

1. Why are return values easier to test than printed output?
2. What is a side effect?
3. Why should a calculation helper avoid calling `input()` directly?
4. What makes `normalize_ticket_code()` easier to test?
5. When should a wrapper still exist?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: arguments, output value, whitespace handling, ValueError
  SEPARATE: pure helper from input/output wrapper
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: compare value, outside change, predictable call, focused rule, shell layer
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: defining functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)

## 🧭 Takeaways

- Testable utility functions are small and predictable.
- Core logic should return values instead of printing.
- Explicit validation makes failure behavior teachable.
- Thin wrappers can be added after the core is tested.
