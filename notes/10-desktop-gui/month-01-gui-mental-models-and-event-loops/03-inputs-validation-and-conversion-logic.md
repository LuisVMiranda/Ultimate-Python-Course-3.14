# 03 - Inputs, Validation, and Conversion Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why text input from a GUI must be validated.
- Convert user-entered text into a numeric value safely.
- Keep conversion logic separate from Tkinter widgets.
- Show useful feedback instead of crashing.
- Test a converter without opening a desktop window.

## 🧠 Layman Explanation

A text box accepts text, not "correct numbers." If a user types `ten`, leaves the field blank, or adds a comma your program did not expect, Python cannot safely calculate with that text until you check it.

Validation is the habit of checking whether input is usable before trusting it. In a GUI, good validation protects the user from confusing crashes and protects the program from bad assumptions.

> Mental model: a text box is a mailbox. You still need to open the letter and check whether it contains what your program asked for.

## 🌍 Why This Matters

Internal desktop apps often sit close to real work: invoices, lab measurements, inventory counts, file paths, customer notes, device settings, and support decisions. A small validation bug can create bad reports, wrong labels, overwritten files, or confusing user behavior.

The professional pattern is simple: accept text at the edge, validate it, convert it into a useful value, and show feedback in language the user can fix.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Entry widget | Text input field | Let the user type a Celsius value |
| Raw input | Original text | `"21.5"` or `"abc"` |
| Parsing | Turning text into a value | Convert text to `float` |
| Validation | Checking acceptability | Reject blank or non-numeric input |
| Feedback | Message shown to user | "Enter a number such as 21.5" |

## 💻 Pure Conversion Function

This conversion function is ordinary Python. It can be tested in any environment.

```python
def celsius_to_fahrenheit_text(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a Celsius value.")

    try:
        celsius = float(cleaned)
    except ValueError as exc:
        raise ValueError("Use a number such as 21.5.") from exc

    fahrenheit = (celsius * 9 / 5) + 32
    return f"{fahrenheit:.1f} F"


def demo() -> None:
    for sample in ["0", "21.5", "100"]:
        print(sample, "C ->", celsius_to_fahrenheit_text(sample))


if __name__ == "__main__":
    demo()
```

## 🧪 Tests For Conversion Behavior

```python
import unittest


def celsius_to_fahrenheit_text(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a Celsius value.")

    try:
        celsius = float(cleaned)
    except ValueError as exc:
        raise ValueError("Use a number such as 21.5.") from exc

    fahrenheit = (celsius * 9 / 5) + 32
    return f"{fahrenheit:.1f} F"


class ConverterTests(unittest.TestCase):
    def test_converts_common_values(self) -> None:
        self.assertEqual(celsius_to_fahrenheit_text("0"), "32.0 F")
        self.assertEqual(celsius_to_fahrenheit_text("100"), "212.0 F")

    def test_allows_surrounding_spaces(self) -> None:
        self.assertEqual(celsius_to_fahrenheit_text(" 21.5 "), "70.7 F")

    def test_rejects_blank_input(self) -> None:
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit_text("   ")

    def test_rejects_words(self) -> None:
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit_text("warm")


if __name__ == "__main__":
    unittest.main()
```

## 🪟 Connecting The Converter To Tkinter

```python
import argparse
import tkinter as tk
from tkinter import ttk


def celsius_to_fahrenheit_text(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a Celsius value.")

    try:
        celsius = float(cleaned)
    except ValueError as exc:
        raise ValueError("Use a number such as 21.5.") from exc

    fahrenheit = (celsius * 9 / 5) + 32
    return f"{fahrenheit:.1f} F"


class ConverterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.input_text = tk.StringVar()
        self.result_text = tk.StringVar(value="Enter Celsius, then convert.")

        root.title("Temperature Converter")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Celsius").grid(row=0, column=0, sticky="w")
        entry = ttk.Entry(frame, textvariable=self.input_text, width=16)
        entry.grid(row=1, column=0, sticky="ew")

        ttk.Button(frame, text="Convert", command=self.handle_convert).grid(row=1, column=1)
        ttk.Label(frame, textvariable=self.result_text).grid(row=2, column=0, columnspan=2, sticky="w")

        entry.focus()

    def handle_convert(self) -> None:
        try:
            result = celsius_to_fahrenheit_text(self.input_text.get())
        except ValueError as exc:
            self.result_text.set(str(exc))
            return

        self.result_text.set(result)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        print(celsius_to_fahrenheit_text("21.5"))
        return

    root = tk.Tk()
    ConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Result | Better Habit |
|---|---|---|
| Calling `float(entry.get())` without handling errors | Bad input crashes the callback | Catch `ValueError` and show feedback |
| Using vague messages like "invalid" | User does not know how to fix it | Give an example of accepted input |
| Testing only happy paths | Blank input and words break later | Test normal and invalid inputs |
| Doing conversion inside the UI method only | Logic is harder to reuse | Put conversion in a pure function |
| Accepting hidden whitespace without thinking | Results may surprise users | Strip surrounding whitespace intentionally |

## 💡 Reminder

User input is always text at first. Treat conversion as a boundary where mistakes are expected, not as a place where users should never fail.

## 🧼 Clean-Code Lens

- Validate near the input boundary.
- Keep error messages specific and calm.
- Use pure functions for calculations.
- Use tests for edge cases before wiring the GUI.
- Avoid hiding important failures with broad `except Exception`.

## 🧪 Practice Tasks

1. Add a Fahrenheit-to-Celsius function that returns text with one decimal place.
2. Add tests for freezing point, boiling point, blank input, and word input.
3. Add a second button to the GUI for Fahrenheit-to-Celsius conversion.
4. Write two feedback messages: one for blank input and one for non-numeric input.

## ✅ Knowledge Check

1. Why is GUI input treated as text first?
2. What exception can `float()` raise for non-numeric text?
3. Why should conversion logic be outside the callback?
4. What makes a validation message useful?
5. Why should tests include invalid input?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: strip, float, formula, formatted result
END

TASK 2
BEGIN
  CONSIDER: expected temperatures, with assertRaises, edge cases
END

TASK 3
BEGIN
  CONSIDER: second callback, shared input_text, result_text
END

TASK 4
BEGIN
  CONSIDER: blank-specific guidance, numeric example
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: Entry returns str, ValueError, testability, actionable feedback, regression protection
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: coupling widget variables](https://docs.python.org/3.14/library/tkinter.html#coupling-widget-variables)
- [Python 3.14 `tkinter.ttk.Entry` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [TkDocs: Entry widgets](https://tkdocs.com/tutorial/widgets.html#entry)

## 🧭 Takeaways

- Text fields provide strings, not trusted values.
- Validation makes GUI tools safer and easier to use.
- Specific feedback helps users correct mistakes.
- Pure conversion functions are easy to test.
- GUI callbacks should coordinate behavior, not hide all logic.
