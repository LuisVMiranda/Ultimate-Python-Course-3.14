import argparse
import tkinter as tk
from tkinter import ttk


FIELD_PLAN = (
    ("Contact Details", ("Name", "Email")),
    ("Ticket Details", ("Priority", "Note")),
)


class GroupedTicketForm:
    def __init__(self, root: tk.Tk) -> None:
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()

        root.title("Grouped Ticket Form")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)

        contact = ttk.LabelFrame(main, text="Contact Details", padding=12)
        contact.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        contact.columnconfigure(1, weight=1)

        ttk.Label(contact, text="Name").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(contact, textvariable=self.name_text).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(contact, text="Email").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(contact, textvariable=self.email_text).grid(row=1, column=1, sticky="ew", pady=4)

        ticket = ttk.LabelFrame(main, text="Ticket Details", padding=12)
        ticket.grid(row=1, column=0, sticky="ew")
        ticket.columnconfigure(1, weight=1)

        ttk.Label(ticket, text="Priority").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            ticket,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(ticket, text="Note").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(ticket, textvariable=self.note_text).grid(row=1, column=1, sticky="ew", pady=4)


def print_layout_plan() -> None:
    for group, fields in FIELD_PLAN:
        print(group + ":")
        for field in fields:
            print(f"  - {field}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the grouped form")
    args = parser.parse_args()

    if not args.show:
        print_layout_plan()
        return

    root = tk.Tk()
    GroupedTicketForm(root)
    root.mainloop()


if __name__ == "__main__":
    main()
