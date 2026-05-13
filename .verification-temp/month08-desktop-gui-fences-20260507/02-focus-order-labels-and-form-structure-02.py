import tkinter as tk
from tkinter import ttk


def build_form(parent: ttk.Frame) -> dict[str, tk.StringVar]:
    values = {
        "name": tk.StringVar(),
        "email": tk.StringVar(),
        "category": tk.StringVar(value="General"),
    }
    labels = [("Name", "name"), ("Email", "email"), ("Category", "category")]

    for row, (label_text, key) in enumerate(labels):
        ttk.Label(parent, text=f"{label_text}:").grid(row=row, column=0, sticky="e", padx=(0, 8), pady=4)
        widget = ttk.Entry(parent, textvariable=values[key])
        if key == "category":
            widget = ttk.Combobox(parent, textvariable=values[key], values=["General", "Billing", "Technical"])
        widget.grid(row=row, column=1, sticky="ew", pady=4)

    parent.columnconfigure(1, weight=1)
    return values
