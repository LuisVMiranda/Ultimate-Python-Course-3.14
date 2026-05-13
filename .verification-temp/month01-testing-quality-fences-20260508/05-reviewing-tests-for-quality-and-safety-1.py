def summarize_status(open_count: int, blocked_count: int) -> str:
    if open_count < 0 or blocked_count < 0:
        raise ValueError("counts cannot be negative")
    if blocked_count > open_count:
        raise ValueError("blocked count cannot exceed open count")
    if open_count == 0:
        return "No open work"
    if blocked_count == 0:
        return f"{open_count} open, none blocked"
    return f"{open_count} open, {blocked_count} blocked"


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_checks() -> None:
    assert summarize_status(0, 0) == "No open work"
    assert summarize_status(3, 0) == "3 open, none blocked"
    assert summarize_status(5, 2) == "5 open, 2 blocked"
    assert_raises(ValueError, summarize_status, -1, 0)
    assert_raises(ValueError, summarize_status, 2, 3)


if __name__ == "__main__":
    run_checks()
    print("Status summary checks passed.")