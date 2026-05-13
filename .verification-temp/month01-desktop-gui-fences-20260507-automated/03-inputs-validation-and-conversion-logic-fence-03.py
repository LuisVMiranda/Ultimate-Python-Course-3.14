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
