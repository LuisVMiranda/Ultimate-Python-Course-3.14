from dataclasses import dataclass
from pathlib import Path
import csv
import tempfile
import unittest


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    customer: str
    status: str


class TicketCsvRepository:
    headers = ["ticket_id", "customer", "status"]

    def save_all(self, path: Path, tickets: list[Ticket]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.headers)
            writer.writeheader()
            for ticket in tickets:
                writer.writerow({
                    "ticket_id": ticket.ticket_id,
                    "customer": ticket.customer,
                    "status": ticket.status,
                })

    def load_all(self, path: Path) -> list[Ticket]:
        with path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != self.headers:
                raise ValueError("Ticket CSV has unexpected columns.")
            return [
                Ticket(int(row["ticket_id"]), row["customer"], row["status"])
                for row in reader
            ]


class TicketCsvRepositoryTests(unittest.TestCase):
    def test_round_trip_uses_temporary_directory(self) -> None:
        repo = TicketCsvRepository()
        tickets = [Ticket(1, "Mina Cole", "new")]

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            repo.save_all(path, tickets)
            loaded = repo.load_all(path)

        self.assertEqual(loaded, tickets)

    def test_bad_headers_are_rejected(self) -> None:
        repo = TicketCsvRepository()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            path.write_text("id,name\n1,Ada\n", encoding="utf-8")

            with self.assertRaises(ValueError):
                repo.load_all(path)


if __name__ == "__main__":
    unittest.main()
