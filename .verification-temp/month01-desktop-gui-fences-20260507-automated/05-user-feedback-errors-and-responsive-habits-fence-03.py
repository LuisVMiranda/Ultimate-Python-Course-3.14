import argparse
import tkinter as tk
from tkinter import ttk


def validation_message(field_name: str, example: str) -> str:
    cleaned_field = field_name.strip()
    cleaned_example = example.strip()
    if not cleaned_field or not cleaned_example:
        return "Check the highlighted field and try again."
    return f"Enter {cleaned_field} such as {cleaned_example}."


class FeedbackApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.status_text = tk.StringVar(value="Ready.")

        root.title("Feedback Practice")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, textvariable=self.status_text).grid(row=0, column=0, sticky="w")
        ttk.Button(frame, text="Show feedback", command=self.handle_feedback).grid(row=1, column=0)

    def handle_feedback(self) -> None:
        self.status_text.set(validation_message("a Celsius value", "21.5"))
        self.root.after(2000, self.clear_status)

    def clear_status(self) -> None:
        self.status_text.set("Ready.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        print(validation_message("a Celsius value", "21.5"))
        return

    root = tk.Tk()
    FeedbackApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
