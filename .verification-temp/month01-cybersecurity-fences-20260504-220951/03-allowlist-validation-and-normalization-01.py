import re
import unittest


ROLE_ALLOWLIST = {"viewer", "editor", "analyst"}
TICKET_PATTERN = re.compile(r"TICKET-[0-9]{4}")


def normalize_role(raw_role: str) -> str:
    return raw_role.strip().lower()


def validate_role(raw_role: str) -> tuple[bool, str]:
    role = normalize_role(raw_role)
    if role not in ROLE_ALLOWLIST:
        return False, "Role must be viewer, editor, or analyst."
    return True, role


def validate_ticket_id(raw_ticket: str) -> tuple[bool, str]:
    ticket = raw_ticket.strip().upper()
    if not TICKET_PATTERN.fullmatch(ticket):
        return False, "Ticket ID must look like TICKET-1234."
    return True, ticket


class ValidationTests(unittest.TestCase):
    def test_role_normalizes_case_and_space(self) -> None:
        self.assertEqual(validate_role(" Editor "), (True, "editor"))

    def test_role_rejects_unknown_role(self) -> None:
        self.assertFalse(validate_role("owner")[0])

    def test_ticket_requires_full_match(self) -> None:
        self.assertEqual(validate_ticket_id("ticket-0420"), (True, "TICKET-0420"))
        self.assertFalse(validate_ticket_id("TICKET-0420-extra")[0])


if __name__ == "__main__":
    unittest.main()
