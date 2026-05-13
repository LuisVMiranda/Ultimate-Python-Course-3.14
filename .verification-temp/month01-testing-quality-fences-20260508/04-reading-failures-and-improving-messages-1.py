def turnaround_days(opened_day: int, closed_day: int) -> int:
    if opened_day < 1 or closed_day < 1:
        raise ValueError("days must be positive")
    if closed_day < opened_day:
        raise ValueError("closed day cannot be before opened day")
    return closed_day - opened_day


def run_checks() -> None:
    assert turnaround_days(1, 1) == 0, "same-day work should take zero days"
    assert turnaround_days(2, 5) == 3, "turnaround is closed day minus opened day"

    try:
        turnaround_days(6, 4)
    except ValueError as error:
        assert "before opened" in str(error), "error should explain reversed dates"
    else:
        raise AssertionError("reversed dates should raise ValueError")


if __name__ == "__main__":
    run_checks()
    print("Failure-message checks passed.")