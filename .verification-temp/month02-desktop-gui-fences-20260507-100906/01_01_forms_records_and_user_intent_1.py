from dataclasses import dataclass


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str

    def summary(self) -> str:
        return f"{self.priority.upper()}: {self.name} <{self.email}> - {self.note}"


def make_demo_ticket() -> ContactTicket:
    return ContactTicket(
        name="Ari Silva",
        email="ari@example.com",
        priority="normal",
        note="Needs a callback about account setup.",
    )


def main() -> None:
    ticket = make_demo_ticket()
    print(ticket.summary())


if __name__ == "__main__":
    main()
