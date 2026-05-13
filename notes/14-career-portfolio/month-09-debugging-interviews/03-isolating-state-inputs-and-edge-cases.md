# Isolating State Inputs And Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between input, state, and edge case.
- Reduce a debugging problem to the smallest meaningful failing example.
- Use table-driven checks to compare expected and actual behavior.
- Discuss edge cases without turning the interview into guesswork.

## 🧠 Layman Explanation

Imagine a vending machine gives the wrong snack. The bug might come from the button you pressed, the machine's stored inventory, or a weird boundary like the last item in a row. Debugging means separating those pieces instead of blaming everything at once.

> Key mental model: isolate one moving part at a time, or you cannot tell which part changed the result.

## 🌍 Why This Matters

Many beginner fixes work only for the example in front of them. Professional debugging asks, "What inputs, stored values, and boundaries make this behavior change?" That mindset helps you explain decisions in interviews and prevents brittle patches in real code.

| Term | Plain Meaning | Debugging Question |
|---|---|---|
| Input | Data passed into the function now | "What value triggered this run?" |
| State | Data the system already remembers | "What was true before this call?" |
| Edge case | Boundary or unusual valid case | "What happens at zero, one, max, or missing?" |
| Invariant | Rule that should stay true | "What should never be broken?" |

## 📚 Concept Walkthrough

Good isolation usually follows this pattern:

1. Freeze the current failing input.
2. Remove unrelated fields.
3. Test one nearby boundary.
4. Name the rule that should remain true.
5. Compare expected and actual results in a small table.

This is not about making the smallest possible code in the world. It is about making the smallest example that still teaches the bug.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class CartItem:
    name: str
    quantity: int
    unit_price_cents: int


def cart_total_cents(items: list[CartItem], discount_cents: int = 0) -> int:
    subtotal = sum(item.quantity * item.unit_price_cents for item in items)
    total = subtotal - discount_cents
    if total < 0:
        return 0
    return total


def check_cart_cases() -> list[str]:
    cases = [
        ("one item", [CartItem("Notebook", 2, 500)], 0, 1000),
        ("empty cart", [], 0, 0),
        ("discount below subtotal", [CartItem("Pen", 1, 300)], 100, 200),
        ("discount above subtotal", [CartItem("Pen", 1, 300)], 500, 0),
    ]

    results: list[str] = []
    for label, items, discount, expected in cases:
        actual = cart_total_cents(items, discount)
        status = "PASS" if actual == expected else "FAIL"
        results.append(f"{label}: {status} expected={expected} actual={actual}")
    return results


if __name__ == "__main__":
    for result in check_cart_cases():
        print(result)
```

This example isolates edge cases around an empty cart and a discount larger than the subtotal. The invariant is simple: the total should never become negative.

## ⚠️ Common Mistakes

- Testing only the happy path.
- Changing several variables at once and losing the cause.
- Treating every unusual case as invalid instead of checking the product rule.
- Forgetting that state from an earlier step can affect the current result.

## 💡 Reminder

An edge case is not a distraction; it is often where the rule becomes visible.

## 🧼 Clean-Code Lens

- Use named case labels so failures are easy to explain.
- Keep calculations separate from display.
- Make invariants explicit in code and interview language.
- Prefer deterministic checks over manual observation.
- Avoid money-like floating-point examples when cents as integers are enough for practice.

## 🧪 Practice Tasks

1. Add a case where an item quantity is zero and explain whether it should be allowed.
2. Write the invariant for the cart total in plain English.
3. Create a small table for a different fictional function with three edge cases.
4. Explain why changing both discount and quantity at once makes isolation harder.
5. Identify one piece of state that a real cart app might remember outside this function.

## ✅ Knowledge Check

1. What is the difference between input and state?
2. Why do edge cases matter in debugging interviews?
3. What invariant appears in the code example?
4. Why are labeled cases useful?
5. What is the risk of changing multiple conditions at once?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: current argument, remembered data, previous action
END

QUESTION 2
BEGIN
  CONSIDER: boundaries, hidden assumptions, professional reasoning
END

QUESTION 3
BEGIN
  CONSIDER: total not negative, discount clamp, expected rule
END

QUESTION 4
BEGIN
  CONSIDER: readable failure, interview explanation, test report
END

QUESTION 5
BEGIN
  WATCH: unclear cause, mixed variables, weak evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Debugging improves when you separate input, state, and edge cases.
- Small labeled examples make interview reasoning easier to follow.
- Invariants turn vague expectations into testable rules.
- Changing one condition at a time keeps evidence clean.

