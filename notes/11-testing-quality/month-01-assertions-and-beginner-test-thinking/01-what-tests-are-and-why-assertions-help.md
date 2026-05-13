# What Tests Are And Why Assertions Help

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain automated tests in everyday language.
- Use `assert` to check an expected result while learning.
- Describe what happens when an assertion fails.
- Avoid using `assert` as the only protection for user input.
- Turn a manual check into a repeatable check.

## 🧠 Layman Explanation

A test is a promise written down in a form the computer can check. Instead of saying, "I think this discount function works," you write a tiny check that says, "When the price is 100 and the discount is 10 percent, the answer should be 90." The computer runs that promise every time you ask.

An assertion is one of the simplest ways to write that promise in Python. The word `assert` means "this must be true right here." If it is true, the program keeps going. If it is false, Python raises an `AssertionError`.

> Key mental model: a test is a saved expectation, not a lucky manual click.

## 🌍 Why This Matters

Professional teams change code constantly. Without tests, every change becomes a guessing game. A beginner can start small: test pure calculations, formatting rules, and validation decisions before learning full test frameworks.

| Habit | Manual Version | Test Version |
|---|---|---|
| Check a calculation | Run once and inspect output | Assert the exact expected value |
| Check a branch | Try one example by hand | Save normal and edge examples |
| Check a bug fix | Click around after fixing | Add a regression check |
| Explain behavior | "It should work" | "This input returns this output" |

## 📚 Concept Walkthrough

The `assert` statement checks a condition. If the condition is false, Python raises `AssertionError`. You can add a short message to make the failure easier to understand.

| Term | Meaning | Practical Use |
|---|---|---|
| Expected value | The result you believe correct code should produce | `90.0` after a 10 percent discount |
| Actual value | What the code really produced | the function return value |
| Assertion | A check that must be true | `assert actual == expected` |
| Failure | A check that was false | signal that code or expectation needs review |
| Regression | A bug that returns after it was fixed | keep a test for the old bug |

One important warning: Python can skip `assert` statements when running with optimization flags. Use assertions for tests and developer checks, not as the only runtime validation for untrusted user input.

## 💻 Code Example: First Assertion Checks

Save this as `first_assertions.py`.

```python
def apply_discount(price: float, percent: float) -> float:
    if price < 0:
        raise ValueError("price cannot be negative")
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return price * (1 - percent / 100)


def run_checks() -> None:
    assert apply_discount(100.0, 10.0) == 90.0
    assert apply_discount(80.0, 0.0) == 80.0
    assert apply_discount(80.0, 100.0) == 0.0
    assert round(apply_discount(19.99, 15.0), 2) == 16.99


if __name__ == "__main__":
    run_checks()
    print("All beginner assertion checks passed.")
```

The validation inside `apply_discount()` uses `raise ValueError`, not `assert`, because invalid prices and percentages are runtime data problems. The assertions live in `run_checks()` because they are learning-time checks.

## ⚠️ Common Mistakes

- Printing a result and calling it tested.
- Testing only the happy path.
- Writing assertions without expected values that can be explained.
- Using `assert` as the only defense against user input.
- Ignoring a failing assertion instead of asking whether the code or expectation is wrong.

## 💡 Reminder

Use `assert` to check your expectations while learning; use explicit validation for real input.

## 🧼 Clean-Code Lens

- Keep the function being tested small.
- Give the check a clear expected value.
- Put checks in a separate function such as `run_checks()`.
- Raise normal exceptions for invalid runtime data.
- Keep failure messages short and specific when the check may be confusing.

## 🧪 Practice Tasks

1. Write a `calculate_tax(subtotal, tax_rate)` function and three assertions.
2. Add a boundary check for zero tax.
3. Add explicit validation for a negative subtotal.
4. Explain why `assert subtotal >= 0` is weaker than raising `ValueError`.
5. Turn one manual print check from older code into an assertion.

## ✅ Knowledge Check

1. What is the everyday meaning of an automated test?
2. What exception does Python raise when an `assert` condition is false?
3. Why should user input validation not rely only on `assert`?
4. What is the difference between an expected value and an actual value?
5. Why is a saved regression check useful after fixing a bug?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: function, expected result, boundary, explicit ValueError
  WATCH: assert is for checks, not user-facing validation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: saved expectation, AssertionError, optimization, expected vs actual, bug prevention
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: the assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official Python 3.14 documentation: AssertionError](https://docs.python.org/3.14/library/exceptions.html#AssertionError)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A test is a repeatable expectation.
- `assert` is a simple way to start test thinking.
- Invalid real-world input should be handled with explicit exceptions.
- A passing check is useful only when the expectation is meaningful.
