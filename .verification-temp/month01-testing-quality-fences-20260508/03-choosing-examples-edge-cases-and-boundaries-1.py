def score_label(score: int) -> str:
    if not 1 <= score <= 5:
        raise ValueError("score must be between 1 and 5")

    labels = {
        1: "Poor",
        2: "Needs review",
        3: "Average",
        4: "Strong",
        5: "Excellent",
    }
    return labels[score]


def assert_raises(expected_error: type[Exception], function, *args) -> None:
    try:
        function(*args)
    except expected_error:
        return
    except Exception as error:
        raise AssertionError(f"expected {expected_error.__name__}, got {type(error).__name__}") from error
    raise AssertionError(f"expected {expected_error.__name__}, but no error was raised")


def run_checks() -> None:
    assert score_label(1) == "Poor"
    assert score_label(3) == "Average"
    assert score_label(5) == "Excellent"
    assert_raises(ValueError, score_label, 0)
    assert_raises(ValueError, score_label, 6)


if __name__ == "__main__":
    run_checks()
    print("Rating boundary checks passed.")