from __future__ import annotations

import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    username: str
    roles: tuple[str, ...]


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    owner: str
    status: str


def can_view_ticket(user: User | None, ticket: Ticket) -> bool:
    if user is None:
        return False
    if ticket.status == "restricted" and "security-reviewer" not in user.roles:
        return False
    if ticket.owner == user.username:
        return True
    if "security-reviewer" in user.roles:
        return True
    return False


class AccessControlTests(unittest.TestCase):
    def test_owner_can_view_open_ticket(self) -> None:
        user = User("maya", ("employee",))
        ticket = Ticket("TCK-1001", "maya", "open")
        self.assertTrue(can_view_ticket(user, ticket))

    def test_other_employee_cannot_view_ticket(self) -> None:
        user = User("noah", ("employee",))
        ticket = Ticket("TCK-1001", "maya", "open")
        self.assertFalse(can_view_ticket(user, ticket))

    def test_restricted_ticket_requires_security_reviewer(self) -> None:
        user = User("maya", ("employee",))
        ticket = Ticket("TCK-1002", "maya", "restricted")
        self.assertFalse(can_view_ticket(user, ticket))

    def test_security_reviewer_can_view_restricted_ticket(self) -> None:
        user = User("ira", ("employee", "security-reviewer"))
        ticket = Ticket("TCK-1002", "maya", "restricted")
        self.assertTrue(can_view_ticket(user, ticket))


if __name__ == "__main__":
    unittest.main()