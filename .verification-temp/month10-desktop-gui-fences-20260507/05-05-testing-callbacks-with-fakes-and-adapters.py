from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class Ticket:
    customer: str
    summary: str


class FakeRepository:
    def __init__(self) -> None:
        self.saved: list[Ticket] = []

    def save(self, ticket: Ticket) -> None:
        self.saved.append(ticket)


class FakeNotifier:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def show_info(self, message: str) -> None:
        self.messages.append(message)


def submit_ticket(
    raw_customer: str,
    raw_summary: str,
    repository: FakeRepository,
    notifier: FakeNotifier,
) -> str:
    customer = raw_customer.strip()
    summary = raw_summary.strip()
    if not customer or len(summary) < 8:
        notifier.show_info("Fix the highlighted fields before saving.")
        return "invalid"

    repository.save(Ticket(customer, summary))
    notifier.show_info("Ticket saved.")
    return "saved"


class SubmitTicketTests(unittest.TestCase):
    def test_valid_submission_saves_and_notifies(self) -> None:
        repo = FakeRepository()
        notifier = FakeNotifier()

        result = submit_ticket(" Ana ", "Keyboard replacement", repo, notifier)

        self.assertEqual(result, "saved")
        self.assertEqual(repo.saved, [Ticket("Ana", "Keyboard replacement")])
        self.assertEqual(notifier.messages, ["Ticket saved."])

    def test_invalid_submission_does_not_save(self) -> None:
        repo = FakeRepository()
        notifier = FakeNotifier()

        result = submit_ticket("", "short", repo, notifier)

        self.assertEqual(result, "invalid")
        self.assertEqual(repo.saved, [])
        self.assertEqual(notifier.messages, ["Fix the highlighted fields before saving."])


if __name__ == "__main__":
    unittest.main()
