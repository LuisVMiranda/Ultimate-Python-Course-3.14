from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str


def build_case(title: str, priority: str, status: str) -> ServiceCase:
    title = " ".join(title.strip().split())
    priority = priority.strip().title()
    status = status.strip().title()
    if not title:
        raise ValueError("Title is required.")
    if priority not in {"Low", "Medium", "High"}:
        raise ValueError("Choose Low, Medium, or High priority.")
    if status not in {"Open", "Waiting", "Resolved"}:
        raise ValueError("Choose Open, Waiting, or Resolved status.")
    return ServiceCase(title=title, priority=priority, status=status)


def demo() -> None:
    case = build_case("  printer offline  ", "high", "open")
    print(f"{case.priority} | {case.status} | {case.title}")


def show_gui() -> None:
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("Service Case Tracker")

    title_var = tk.StringVar()
    priority_var = tk.StringVar(value="Medium")
    status_var = tk.StringVar(value="Open")
    message_var = tk.StringVar(value="Ready.")
    saved_cases: list[ServiceCase] = []

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")
    root.columnconfigure(0, weight=1)

    ttk.Label(frame, text="Title").grid(row=0, column=0, sticky="w")
    title_entry = ttk.Entry(frame, textvariable=title_var, width=36)
    title_entry.grid(row=0, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="Priority").grid(row=1, column=0, sticky="w")
    ttk.Combobox(
        frame,
        textvariable=priority_var,
        values=("Low", "Medium", "High"),
        state="readonly",
    ).grid(row=1, column=1, sticky="ew", pady=4)

    ttk.Label(frame, text="Status").grid(row=2, column=0, sticky="w")
    ttk.Combobox(
        frame,
        textvariable=status_var,
        values=("Open", "Waiting", "Resolved"),
        state="readonly",
    ).grid(row=2, column=1, sticky="ew", pady=4)

    listbox = tk.Listbox(frame, height=6)
    listbox.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=8)
    frame.columnconfigure(1, weight=1)

    def refresh_list() -> None:
        listbox.delete(0, tk.END)
        for case in saved_cases:
            listbox.insert(tk.END, f"{case.priority} | {case.status} | {case.title}")

    def save_case() -> None:
        try:
            saved_cases.append(
                build_case(title_var.get(), priority_var.get(), status_var.get())
            )
        except ValueError as error:
            message_var.set(str(error))
            return
        title_var.set("")
        refresh_list()
        message_var.set("Case saved.")

    ttk.Button(frame, text="Save Case", command=save_case).grid(row=3, column=1, sticky="e")
    ttk.Label(frame, textvariable=message_var).grid(row=5, column=0, columnspan=2, sticky="w")
    root.bind("<Control-Return>", lambda _event: save_case())
    title_entry.focus_set()
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Service case tracker shell")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    args = parser.parse_args()
    if args.show:
        show_gui()
    else:
        demo()


if __name__ == "__main__":
    main()
