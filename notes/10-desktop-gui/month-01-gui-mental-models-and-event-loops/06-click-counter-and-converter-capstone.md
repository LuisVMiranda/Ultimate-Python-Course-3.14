# 06 - Click Counter and Converter Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine a click counter and temperature converter into one beginner desktop app.
- Keep state, calculation, validation, and UI code separated.
- Run deterministic tests without opening the GUI.
- Launch the desktop window only with an explicit flag.
- Explain what makes the capstone portfolio-ready for a first GUI month.

## 🧠 Layman Explanation

The capstone is a small control panel. One part counts clicks. Another part converts temperatures. The app is intentionally simple, but the structure is professional: important rules live in ordinary Python classes and functions, while Tkinter handles display and user actions.

This is how bigger desktop apps grow safely. You start with a thin screen, a tested core, and clear feedback.

> Mental model: the GUI is the steering wheel and dashboard; the tested Python core is the engine underneath.

## 🌍 Why This Matters

A first GUI project should prove more than "I can open a window." It should show that you can separate responsibilities, validate input, test core behavior, and avoid surprising side effects. Those habits matter in internal tools, lab apps, operations utilities, data-review screens, and local automation dashboards.

This capstone also prepares you for later desktop topics: forms, files, settings, lists, dialogs, long-running work, accessibility, local storage, and packaging.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| State model | Remember app state | `Counter` tracks click count |
| Conversion function | Calculate safely | `celsius_to_fahrenheit_text()` |
| Feedback helpers | Explain results and mistakes | Validation messages |
| UI class | Build widgets and connect callbacks | `CounterConverterApp` |
| CLI entry point | Decide test, demo, or GUI launch | `--test`, default demo, `--show` |

## 💻 Complete Capstone

Save this as `counter_converter.py`.

```python
import argparse
import tkinter as tk
import unittest
from dataclasses import dataclass
from tkinter import ttk


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


def celsius_to_fahrenheit_text(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a Celsius value such as 21.5.")

    try:
        celsius = float(cleaned)
    except ValueError as exc:
        raise ValueError("Use a number such as 21.5.") from exc

    fahrenheit = (celsius * 9 / 5) + 32
    return f"{fahrenheit:.1f} F"


class CounterConverterApp:
    def __init__(self, root: tk.Tk, counter: Counter) -> None:
        self.root = root
        self.counter = counter
        self.count_text = tk.StringVar(value=counter.label_text())
        self.celsius_text = tk.StringVar()
        self.result_text = tk.StringVar(value="Enter Celsius, then convert.")

        root.title("Counter and Converter")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)

        self.build_counter_section(main)
        self.build_converter_section(main)

    def build_counter_section(self, parent: ttk.Frame) -> None:
        section = ttk.LabelFrame(parent, text="Click Counter", padding=12)
        section.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        ttk.Label(section, textvariable=self.count_text).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Button(section, text="Click", command=self.handle_click).grid(row=1, column=0, padx=(0, 8), pady=(8, 0))
        ttk.Button(section, text="Reset", command=self.handle_reset).grid(row=1, column=1, pady=(8, 0))

    def build_converter_section(self, parent: ttk.Frame) -> None:
        section = ttk.LabelFrame(parent, text="Temperature Converter", padding=12)
        section.grid(row=1, column=0, sticky="ew")
        section.columnconfigure(1, weight=1)

        ttk.Label(section, text="Celsius").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(section, textvariable=self.celsius_text).grid(row=0, column=1, sticky="ew")
        ttk.Button(section, text="Convert", command=self.handle_convert).grid(row=1, column=1, sticky="e", pady=8)
        ttk.Label(section, textvariable=self.result_text).grid(row=2, column=0, columnspan=2, sticky="w")

    def refresh_count(self) -> None:
        self.count_text.set(self.counter.label_text())

    def handle_click(self) -> None:
        self.counter.increment()
        self.refresh_count()

    def handle_reset(self) -> None:
        self.counter.reset()
        self.refresh_count()

    def handle_convert(self) -> None:
        try:
            result = celsius_to_fahrenheit_text(self.celsius_text.get())
        except ValueError as exc:
            self.result_text.set(str(exc))
            return

        self.result_text.set(result)


class CapstoneTests(unittest.TestCase):
    def test_counter_increment_and_reset(self) -> None:
        counter = Counter()
        self.assertEqual(counter.increment(), 1)
        self.assertEqual(counter.increment(), 2)
        self.assertEqual(counter.reset(), 0)

    def test_counter_label_uses_singular_and_plural(self) -> None:
        self.assertEqual(Counter(1).label_text(), "1 click")
        self.assertEqual(Counter(2).label_text(), "2 clicks")

    def test_converter_common_values(self) -> None:
        self.assertEqual(celsius_to_fahrenheit_text("0"), "32.0 F")
        self.assertEqual(celsius_to_fahrenheit_text("100"), "212.0 F")

    def test_converter_rejects_bad_input(self) -> None:
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit_text("not a number")


def run_demo() -> None:
    counter = Counter()
    counter.increment()
    counter.increment()
    print(counter.label_text())
    print("21.5 C ->", celsius_to_fahrenheit_text("21.5"))


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CapstoneTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop GUI")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo()
        return

    root = tk.Tk()
    CounterConverterApp(root, Counter())
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧪 Verification Workflow

| Command | What It Proves | Window Opens? |
|---|---|---|
| `python counter_converter.py` | Core demo works | No |
| `python counter_converter.py --test` | Unit tests pass | No |
| `python counter_converter.py --show` | GUI can be launched manually | Yes |
| `python -m tkinter` | Tkinter installation works | Yes |

## ⚠️ Common Mistakes

| Mistake | Risk | Fix |
|---|---|---|
| Only building a visual demo | No proof the logic works | Add tests for core behavior |
| Launching GUI by default in automation | Verification may hang | Keep `--show` explicit |
| Hiding validation in widgets | Conversion logic is hard to reuse | Use a normal function |
| Making the app class calculate everything | UI becomes the business layer | Keep calculations outside the app class |
| Ignoring bad input | User sees crashes or wrong output | Show clear feedback |

## 💡 Reminder

A beginner GUI portfolio project becomes more credible when it is small, useful, testable, and easy to run safely.

## 🧼 Clean-Code Lens

- Keep state in `Counter`.
- Keep conversion in `celsius_to_fahrenheit_text()`.
- Keep Tkinter widget wiring in `CounterConverterApp`.
- Keep `--test`, default demo, and `--show` as separate launch paths.
- Keep callback methods short and named after user actions.

## 🧪 Practice Tasks

1. Add a Fahrenheit-to-Celsius conversion function and test it.
2. Add a second converter button to the GUI.
3. Add a "Clear" button that resets the input and result message.
4. Write a short README for your capstone explaining how to run demo, tests, and GUI mode.
5. Add one screenshot only after manually launching the GUI and confirming it displays correctly.

## ✅ Knowledge Check

1. Why does the capstone keep `--show` separate from the default run?
2. Which parts of the app are safe to test without a window?
3. Why is the app class not the best place for temperature math?
4. What does the `--test` path prove?
5. What would make this capstone stronger for a portfolio?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: formula, formatting, blank input, word input
END

TASK 2
BEGIN
  CONSIDER: second callback, shared Entry, result StringVar
END

TASK 3
BEGIN
  CONSIDER: input_text set empty, result_text default message
END

TASK 4
BEGIN
  CONSIDER: commands, purpose, test evidence, launch flag
END

TASK 5
BEGIN
  CONSIDER: manual GUI verification, image path, honest current state
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: avoid hanging automation, Counter and converter function, separation of concerns, regression tests, README and screenshot evidence
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Basic widgets](https://tkdocs.com/tutorial/widgets.html)

## 🧭 Takeaways

- A GUI capstone should prove structure, not just window creation.
- Testable core logic protects beginner desktop apps from regressions.
- Explicit launch flags keep examples safe in automated environments.
- Clear feedback makes tools easier to trust.
- This project prepares you for forms, files, settings, and packaging later in the realm.
