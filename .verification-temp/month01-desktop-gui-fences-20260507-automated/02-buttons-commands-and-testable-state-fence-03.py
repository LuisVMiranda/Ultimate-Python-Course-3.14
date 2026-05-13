import argparse
import tkinter as tk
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


class CounterApp:
    def __init__(self, root: tk.Tk, counter: Counter) -> None:
        self.root = root
        self.counter = counter
        self.count_text = tk.StringVar(value=self.counter.label_text())

        root.title("Click Counter")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, textvariable=self.count_text).grid(row=0, column=0, columnspan=2)
        ttk.Button(frame, text="Click", command=self.handle_click).grid(row=1, column=0)
        ttk.Button(frame, text="Reset", command=self.handle_reset).grid(row=1, column=1)

    def refresh(self) -> None:
        self.count_text.set(self.counter.label_text())

    def handle_click(self) -> None:
        self.counter.increment()
        self.refresh()

    def handle_reset(self) -> None:
        self.counter.reset()
        self.refresh()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        counter = Counter()
        counter.increment()
        print(counter.label_text())
        return

    root = tk.Tk()
    CounterApp(root, Counter())
    root.mainloop()


if __name__ == "__main__":
    main()
