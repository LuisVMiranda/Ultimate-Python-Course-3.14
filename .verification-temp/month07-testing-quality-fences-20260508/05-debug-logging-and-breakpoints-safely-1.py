from __future__ import annotations

import logging


LOGGER = logging.getLogger("support_debug")


def redact_identifier(identifier: str) -> str:
    compact = identifier.strip()
    if len(compact) <= 4:
        return "***"
    return f"{compact[:2]}***{compact[-2:]}"


def choose_escalation_lane(ticket_id: str, priority: str, has_private_note: bool) -> str:
    safe_ticket = redact_identifier(ticket_id)
    normalized_priority = priority.strip().lower()
    LOGGER.debug("evaluating ticket=%s priority=%s", safe_ticket, normalized_priority)

    if has_private_note:
        LOGGER.debug("ticket=%s routed to privacy review", safe_ticket)
        return "privacy-review"
    if normalized_priority in {"critical", "urgent"}:
        LOGGER.debug("ticket=%s routed to urgent lane", safe_ticket)
        return "urgent"
    LOGGER.debug("ticket=%s routed to normal lane", safe_ticket)
    return "normal"


def test_debug_logs_redact_ticket_identifier(caplog) -> None:
    import logging

    caplog.set_level(logging.DEBUG, logger="support_debug")

    lane = choose_escalation_lane("TICKET-12345", " urgent ", False)

    assert lane == "urgent"
    output = caplog.text
    assert "TI***45" in output
    assert "TICKET-12345" not in output


def test_private_note_takes_privacy_lane(caplog) -> None:
    import logging

    caplog.set_level(logging.DEBUG, logger="support_debug")

    lane = choose_escalation_lane("ABCD", "critical", True)

    assert lane == "privacy-review"
    assert "ABCD" not in caplog.text
    assert "***" in caplog.text


def test_normal_priority_uses_normal_lane() -> None:
    assert choose_escalation_lane("TICKET-200", "normal", False) == "normal"


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))
