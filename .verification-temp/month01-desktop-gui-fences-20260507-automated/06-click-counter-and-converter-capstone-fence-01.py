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
