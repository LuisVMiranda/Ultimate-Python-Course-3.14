from __future__ import annotations

import asyncio
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    priority: str


async def enrich_ticket(ticket: Ticket) -> tuple[str, int]:
    await asyncio.sleep(0)
    score_by_priority = {"low": 1, "normal": 2, "high": 3}
    return ticket.ticket_id, score_by_priority[ticket.priority]


async def enrich_all(tickets: tuple[Ticket, ...]) -> tuple[tuple[str, int], ...]:
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(enrich_ticket(ticket)) for ticket in tickets]
    return tuple(task.result() for task in tasks)


class AsyncEnrichmentTests(unittest.IsolatedAsyncioTestCase):
    async def test_enriches_every_ticket(self) -> None:
        tickets = (
            Ticket("TICKET-0001", "low"),
            Ticket("TICKET-0002", "high"),
        )
        enriched = await enrich_all(tickets)
        self.assertEqual(enriched, (("TICKET-0001", 1), ("TICKET-0002", 3)))


if __name__ == "__main__":
    unittest.main()