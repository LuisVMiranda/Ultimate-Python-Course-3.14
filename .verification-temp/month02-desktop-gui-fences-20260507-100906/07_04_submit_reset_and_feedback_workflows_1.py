from dataclasses import dataclass, field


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


def main() -> None:
    controller = TicketFormController()
    print(controller.submit("Ari", "ari@example.com", "normal", "Needs callback."))
    print(controller.feedback)
    print(len(controller.records))


if __name__ == "__main__":
    main()
