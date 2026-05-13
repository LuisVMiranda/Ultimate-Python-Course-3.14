from __future__ import annotations

from dataclasses import dataclass
import argparse
import unittest


@dataclass(frozen=True)
class TicketDraft:
    customer: str
    summary: str
    priority: str


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    customer: str
    summary: str
    priority: str
    status: str = "new"


class InMemoryTicketRepository:
    def __init__(self) -> None:
        self._tickets: list[Ticket] = []

    def add(self, draft: TicketDraft) -> Ticket:
        ticket = Ticket(
            ticket_id=len(self._tickets) + 1,
            customer=draft.customer.strip(),
            summary=draft.summary.strip(),
            priority=draft.priority,
        )
        self._tickets.append(ticket)
        return ticket

    def list_all(self) -> list[Ticket]:
        return list(self._tickets)


class TicketService:
    valid_priorities = {"low", "normal", "urgent"}

    def __init__(self, repository: InMemoryTicketRepository) -> None:
        self.repository = repository

    def validate(self, draft: TicketDraft) -> list[str]:
        errors: list[str] = []
        if not draft.customer.strip():
            errors.append("Customer is required.")
        if len(draft.summary.strip()) < 8:
            errors.append("Summary must be at least 8 characters.")
        if draft.priority not in self.valid_priorities:
            errors.append("Priority must be low, normal, or urgent.")
        return errors

    def submit(self, draft: TicketDraft) -> tuple[str, Ticket | None]:
        errors = self.validate(draft)
        if errors:
            return ("Fix: " + " ".join(errors), None)
        ticket = self.repository.add(draft)
        return (f"Saved ticket #{ticket.ticket_id}.", ticket)

    def rows(self) -> list[tuple[str, str, str, str]]:
        return [format_ticket_row(ticket) for ticket in self.repository.list_all()]


def format_ticket_row(ticket: Ticket) -> tuple[str, str, str, str]:
    priority_label = {
        "low": "Low",
        "normal": "Normal",
        "urgent": "Urgent",
    }.get(ticket.priority, "Unknown")
    return (str(ticket.ticket_id), ticket.customer, priority_label, ticket.status.title())


def run_demo() -> None:
    service = TicketService(InMemoryTicketRepository())
    message, _ticket = service.submit(
        TicketDraft("Riley Stone", "Cannot print invoices", "urgent")
    )
    print(message)
    for row in service.rows():
        print(" | ".join(row))


def show_gui() -> None:
    import tkinter as tk
    from tkinter import ttk

    service = TicketService(InMemoryTicketRepository())

    root = tk.Tk()
    root.title("Tested Ticket Core")

    customer = tk.StringVar()
    summary = tk.StringVar()
    priority = tk.StringVar(value="normal")
    status = tk.StringVar(value="Ready.")

    ttk.Label(root, text="Customer").grid(row=0, column=0, sticky="w", padx=8, pady=4)
    ttk.Entry(root, textvariable=customer).grid(row=0, column=1, sticky="ew", padx=8)
    ttk.Label(root, text="Summary").grid(row=1, column=0, sticky="w", padx=8, pady=4)
    ttk.Entry(root, textvariable=summary).grid(row=1, column=1, sticky="ew", padx=8)
    ttk.Label(root, text="Priority").grid(row=2, column=0, sticky="w", padx=8, pady=4)
    ttk.Combobox(root, textvariable=priority, values=("low", "normal", "urgent")).grid(
        row=2, column=1, sticky="ew", padx=8
    )

    columns = ("id", "customer", "priority", "status")
    table = ttk.Treeview(root, columns=columns, show="headings", height=5)
    for column in columns:
        table.heading(column, text=column.title())
    table.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)

    def refresh_rows() -> None:
        table.delete(*table.get_children())
        for row in service.rows():
            table.insert("", "end", values=row)

    def submit_from_widgets() -> None:
        message, _ticket = service.submit(
            TicketDraft(customer.get(), summary.get(), priority.get())
        )
        status.set(message)
        refresh_rows()

    ttk.Button(root, text="Submit", command=submit_from_widgets).grid(
        row=3, column=1, sticky="e", padx=8, pady=8
    )
    ttk.Label(root, textvariable=status).grid(row=5, column=0, columnspan=2, sticky="w", padx=8)

    root.columnconfigure(1, weight=1)
    root.rowconfigure(4, weight=1)
    root.mainloop()


class TicketServiceTests(unittest.TestCase):
    def test_invalid_draft_returns_message_and_no_ticket(self) -> None:
        service = TicketService(InMemoryTicketRepository())
        message, ticket = service.submit(TicketDraft("", "short", "normal"))

        self.assertIsNone(ticket)
        self.assertIn("Customer is required.", message)
        self.assertEqual(service.rows(), [])

    def test_valid_draft_is_saved(self) -> None:
        service = TicketService(InMemoryTicketRepository())
        message, ticket = service.submit(
            TicketDraft("Ari Vega", "Set up new laptop", "normal")
        )

        self.assertEqual(message, "Saved ticket #1.")
        self.assertEqual(ticket.ticket_id if ticket else None, 1)

    def test_rows_are_display_ready(self) -> None:
        service = TicketService(InMemoryTicketRepository())
        service.submit(TicketDraft("Ari Vega", "Set up new laptop", "urgent"))

        self.assertEqual(service.rows(), [("1", "Ari Vega", "Urgent", "New")])

    def test_repository_returns_copy(self) -> None:
        repository = InMemoryTicketRepository()
        repository.add(TicketDraft("Lee", "Reset badge access", "low"))
        listed = repository.list_all()
        listed.clear()

        self.assertEqual(len(repository.list_all()), 1)

    def test_unknown_priority_is_rejected(self) -> None:
        service = TicketService(InMemoryTicketRepository())
        message, ticket = service.submit(
            TicketDraft("Sam", "Reset badge access", "critical")
        )

        self.assertIsNone(ticket)
        self.assertIn("Priority must be low, normal, or urgent.", message)


def main() -> None:
    parser = argparse.ArgumentParser(description="Tested desktop core capstone")
    parser.add_argument("--test", action="store_true", help="run unit tests")
    parser.add_argument("--show", action="store_true", help="open the Tkinter window")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["tested_desktop_core"], exit=False)
    elif args.show:
        show_gui()
    else:
        run_demo()


if __name__ == "__main__":
    main()
