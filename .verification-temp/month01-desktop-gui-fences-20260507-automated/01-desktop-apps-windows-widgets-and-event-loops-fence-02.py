import argparse
import tkinter as tk
from tkinter import ttk


def build_window() -> tk.Tk:
    root = tk.Tk()
    root.title("First Desktop Window")

    frame = ttk.Frame(root, padding=16)
    frame.grid(row=0, column=0, sticky="nsew")

    message = ttk.Label(
        frame,
        text="Hello from a Python 3.14 desktop app!",
    )
    message.grid(row=0, column=0, padx=8, pady=8)

    close_button = ttk.Button(frame, text="Close", command=root.destroy)
    close_button.grid(row=1, column=0, padx=8, pady=8)

    return root


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the GUI window")
    args = parser.parse_args()

    if not args.show:
        print("GUI launch skipped. Run with --show to open the window.")
        return

    root = build_window()
    root.mainloop()


if __name__ == "__main__":
    main()
