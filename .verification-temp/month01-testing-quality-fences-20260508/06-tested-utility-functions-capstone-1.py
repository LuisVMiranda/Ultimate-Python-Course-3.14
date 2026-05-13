from __future__ import annotations

import argparse


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


def normalize_ticket_code(raw_code: str) -> str:
    cleaned = raw_code.strip().upper().replace(" ", "-")
    if not cleaned:
        raise ValueError("ticket code is required")
    if len(cleaned) > 16:
        raise ValueError("ticket code must be 16 characters or fewer")
    return cleaned


def priority_label(priority: str) -> str:
    cleaned = priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return f"Priority: {cleaned}"


def turnaround_days(opened_day: int, closed_day: int) -> int:
    if opened_day < 1 or closed_day < 1:
        raise ValueError("days must be positive")
    if closed_day < opened_day:
        raise ValueError("closed day cannot be before opened day")
    return closed_day - opened_day


def average_score(scores: list[int]) -> float:
    if not scores:
        raise ValueError("at least one score is required")
    for score in scores:
        if not 1 <= score <= 5:
            raise ValueError("scores must be between 1 and 5")
    return round(sum(scores) / len(scores), 2)


def ticket_summary(raw_code: str, priority: str, opened_day: int, closed_day: int, scores: list[int]) -> str:
    code = normalize_ticket_code(raw_code)
    label = priority_label(priority)
    days = turnaround_days(opened_day, closed_day)
    score = average_score(scores)
    return f"{code} | {label} | {days} day(s) | average score {score}"


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_tests() -> None:
    assert normalize_ticket_code(" ab 123 ") == "AB-123"
    assert priority_label("high") == "Priority: High"
    assert turnaround_days(3, 3) == 0
    assert turnaround_days(3, 8) == 5
    assert average_score([5, 4, 4]) == 4.33
    assert ticket_summary("desk 7", "normal", 2, 5, [3, 4]) == (
        "DESK-7 | Priority: Normal | 3 day(s) | average score 3.5"
    )

    assert_raises(ValueError, normalize_ticket_code, "   ")
    assert_raises(ValueError, priority_label, "urgent")
    assert_raises(ValueError, turnaround_days, 7, 2)
    assert_raises(ValueError, average_score, [])
    assert_raises(ValueError, average_score, [4, 6])


def run_demo() -> None:
    print(ticket_summary("demo 42", "high", 4, 9, [5, 5, 4]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Demonstrate tested support utility functions.")
    parser.add_argument("--test", action="store_true", help="run assertion checks")
    args = parser.parse_args()

    if args.test:
        run_tests()
        print("All support utility checks passed.")
        return

    run_demo()


if __name__ == "__main__":
    main()