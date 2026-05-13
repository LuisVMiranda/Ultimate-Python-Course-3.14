import argparse
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


class TicketFormApp:
    def __init__(self, root: tk.Tk) -> None:
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()

        root.title("Contact Ticket")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.name_text, width=28).grid(row=0, column=1, sticky="ew")

        ttk.Label(frame, text="Email").grid(row=1, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.email_text, width=28).grid(row=1, column=1, sticky="ew")

        ttk.Label(frame, text="Priority").grid(row=2, column=0, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=2, column=1, sticky="w")

        ttk.Label(frame, text="Note").grid(row=3, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.note_text, width=28).grid(row=3, column=1, sticky="ew")


def demo() -> None:
    ticket = ContactTicket("Ari Silva", "ari@example.com", "normal", "Callback requested.")
    print(ticket)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop form")
    args = parser.parse_args()

    if not args.show:
        demo()
        return

    root = tk.Tk()
    TicketFormApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
