from __future__ import annotations

import json
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class WorkMessage:
    ticket_id: str
    priority: int
    text: str


def parse_work_message(raw_json: str) -> WorkMessage:
    data = json.loads(raw_json)
    ticket_id = str(data.get("ticket_id", "")).strip()
    text = str(data.get("text", "")).strip()
    priority = data.get("priority")

    if not ticket_id or not text:
        raise ValueError("ticket_id and text are required")
    if not isinstance(priority, int) or priority < 1 or priority > 5:
        raise ValueError("priority must be an integer from 1 to 5")

    return WorkMessage(ticket_id=ticket_id, priority=priority, text=text)


def summarize_message(message: WorkMessage) -> dict[str, object]:
    words = message.text.split()
    return {
        "ticket_id": message.ticket_id,
        "priority": message.priority,
        "word_count": len(words),
        "has_refund_keyword": "refund" in {word.lower().strip(".,!?") for word in words},
    }


def main() -> None:
    message = WorkMessage("TCK-100", 2, "Customer asks for refund status.")
    raw = json.dumps(asdict(message))
    parsed = parse_work_message(raw)
    print(summarize_message(parsed))


if __name__ == "__main__":
    main()