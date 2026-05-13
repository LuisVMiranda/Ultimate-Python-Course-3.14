def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    return cleaned


def build_ticket_label(raw_code: str, priority: str) -> str:
    code = normalize_ticket_code(raw_code)
    clean_priority = priority.strip().title()
    if clean_priority not in {"Low", "Normal", "High"}:
        raise ValueError("priority must be Low, Normal, or High")
    return f"{code} [{clean_priority}]"


def run_checks() -> None:
    assert normalize_ticket_code(" ab 123 ") == "AB-123"
    assert build_ticket_label("help 7", "high") == "HELP-7 [High]"
    assert build_ticket_label("desk", " normal ") == "DESK [Normal]"


if __name__ == "__main__":
    run_checks()
    print("Ticket helper checks passed.")