import argparse
import tkinter as tk
from tkinter import ttk


class ConverterLayoutApp:
    def __init__(self, root: tk.Tk) -> None:
        self.input_text = tk.StringVar()
        self.result_text = tk.StringVar(value="Result appears here.")

        root.title("Layout Practice")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(1, weight=1)

        ttk.Label(main, text="Temperature Converter").grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 12),
        )

        ttk.Label(main, text="Celsius").grid(row=1, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(main, textvariable=self.input_text).grid(row=1, column=1, sticky="ew")

        ttk.Button(main, text="Convert", command=self.handle_convert).grid(
            row=2,
            column=1,
            sticky="e",
            pady=8,
        )

        ttk.Label(main, textvariable=self.result_text).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
        )

    def handle_convert(self) -> None:
        self.result_text.set("Layout works; conversion comes from lesson 03.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        print("Layout example is ready. Run with --show to inspect it.")
        return

    root = tk.Tk()
    ConverterLayoutApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
