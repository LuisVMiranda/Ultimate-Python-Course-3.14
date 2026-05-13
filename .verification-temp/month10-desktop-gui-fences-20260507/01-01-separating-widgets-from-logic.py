from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class TicketDraft:
    customer: str
    summary: str
    priority: str


VALID_PRIORITIES = {"low", "normal", "urgent"}


def validate_ticket(draft: TicketDraft) -> list[str]:
    errors: list[str] = []
    if not draft.customer.strip():
        errors.append("Customer name is required.")
    if len(draft.summary.strip()) < 8:
        errors.append("Summary must be at least 8 characters.")
    if draft.priority not in VALID_PRIORITIES:
        errors.append("Priority must be low, normal, or urgent.")
    return errors


def save_button_state(draft: TicketDraft) -> str:
    return "normal" if not validate_ticket(draft) else "disabled"


class TicketValidationTests(unittest.TestCase):
    def test_valid_ticket_enables_save(self) -> None:
        draft = TicketDraft("Maya Chen", "Printer keeps jamming", "normal")
        self.assertEqual(save_button_state(draft), "normal")

    def test_short_summary_disables_save(self) -> None:
        draft = TicketDraft("Maya Chen", "Jam", "normal")
        self.assertEqual(save_button_state(draft), "disabled")


if __name__ == "__main__":
    unittest.main()
