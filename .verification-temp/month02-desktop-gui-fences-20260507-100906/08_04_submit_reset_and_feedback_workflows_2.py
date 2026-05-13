import argparse
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import ttk


ALLOWED_PRIORITIES = {"low", "normal", "high"}


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


@dataclass
class TicketFormController:
    records: list[ContactTicket] = field(default_factory=list)
    feedback: str = "Enter a ticket, then submit."

    def submit(self, name: str, email: str, priority: str, note: str) -> bool:
        cleaned_name = " ".join(name.strip().split())
        cleaned_email = email.strip().lower()
        cleaned_priority = priority.strip().lower()
        cleaned_note = " ".join(note.strip().split())
        errors: list[str] = []

        if not cleaned_name:
            errors.append("Name is required.")
        if "@" not in cleaned_email:
            errors.append("Email should include @.")
        if cleaned_priority not in ALLOWED_PRIORITIES:
            errors.append("Priority must be low, normal, or high.")
        if not cleaned_note:
            errors.append("Note is required.")

        if errors:
            self.feedback = "Fix: " + " ".join(errors)
            return False

        self.records.append(ContactTicket(cleaned_name, cleaned_email, cleaned_priority, cleaned_note))
        self.feedback = f"Saved ticket for {cleaned_name}."
        return True

    def reset_feedback(self) -> None:
        self.feedback = "Form reset. Enter a new ticket."


class TicketWorkflowApp:
    def __init__(self, root: tk.Tk, controller: TicketFormController) -> None:
        self.controller = controller
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()
        self.feedback_text = tk.StringVar(value=controller.feedback)

        root.title("Ticket Workflow")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        fields = (
            ("Name", self.name_text),
            ("Email", self.email_text),
            ("Note", self.note_text),
        )
        for row, (label, variable) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
            ttk.Entry(frame, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Priority").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            frame,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w", pady=4)

        ttk.Button(frame, text="Submit", command=self.handle_submit).grid(row=4, column=0, pady=(12, 0))
        ttk.Button(frame, text="Reset", command=self.handle_reset).grid(row=4, column=1, sticky="w", pady=(12, 0))
        ttk.Label(frame, textvariable=self.feedback_text).grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def handle_submit(self) -> None:
        saved = self.controller.submit(
            self.name_text.get(),
            self.email_text.get(),
            self.priority_text.get(),
            self.note_text.get(),
        )
        self.feedback_text.set(self.controller.feedback)
        if saved:
            self.name_text.set("")
            self.email_text.set("")
            self.note_text.set("")
            self.priority_text.set("normal")

    def handle_reset(self) -> None:
        self.name_text.set("")
        self.email_text.set("")
        self.note_text.set("")
        self.priority_text.set("normal")
        self.controller.reset_feedback()
        self.feedback_text.set(self.controller.feedback)


def demo() -> None:
    controller = TicketFormController()
    controller.submit("Ari", "ari@example.com", "normal", "Needs callback.")
    print(controller.feedback)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the workflow form")
    args = parser.parse_args()

    if not args.show:
        demo()
        return

    root = tk.Tk()
    TicketWorkflowApp(root, TicketFormController())
    root.mainloop()


if __name__ == "__main__":
    main()
