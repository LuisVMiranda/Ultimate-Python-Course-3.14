from __future__ import annotations

from dataclasses import dataclass
from queue import Queue
from threading import Thread


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    message: str


@dataclass(frozen=True)
class TicketResult:
    ticket_id: str
    category: str


STOP = object()


def classify(ticket: Ticket) -> TicketResult:
    text = ticket.message.lower()
    if "password" in text:
        category = "account"
    elif "slow" in text:
        category = "performance"
    else:
        category = "general"
    return TicketResult(ticket.ticket_id, category)


def worker(work_queue: Queue[Ticket | object], results: list[TicketResult]) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is STOP:
                return
            results.append(classify(item))
        finally:
            work_queue.task_done()


def run_demo() -> list[TicketResult]:
    work_queue: Queue[Ticket | object] = Queue()
    results: list[TicketResult] = []
    thread = Thread(target=worker, args=(work_queue, results), name="ticket-worker")
    thread.start()

    tickets = [
        Ticket("T-001", "Password reset link expired."),
        Ticket("T-002", "Dashboard feels slow today."),
        Ticket("T-003", "Please update the billing contact."),
    ]
    for ticket in tickets:
        work_queue.put(ticket)
    work_queue.put(STOP)

    work_queue.join()
    thread.join(timeout=1)
    return sorted(results, key=lambda result: result.ticket_id)


if __name__ == "__main__":
    for result in run_demo():
        print(f"{result.ticket_id}: {result.category}")