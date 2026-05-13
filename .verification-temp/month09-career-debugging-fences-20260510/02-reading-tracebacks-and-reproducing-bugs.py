import traceback


def average_response_time(milliseconds: list[int]) -> float:
    total = sum(milliseconds)
    return total / len(milliseconds)


def reproduce_average_bug() -> str:
    fictional_input: list[int] = []
    try:
        average_response_time(fictional_input)
    except ZeroDivisionError as error:
        formatted = traceback.format_exception_only(type(error), error)
        return "".join(formatted).strip()
    raise AssertionError("Expected the empty input to reproduce the bug.")


def safe_average_response_time(milliseconds: list[int]) -> float:
    if not milliseconds:
        raise ValueError("Cannot average an empty response-time list.")
    return sum(milliseconds) / len(milliseconds)


if __name__ == "__main__":
    print(reproduce_average_bug())
    print(safe_average_response_time([120, 95, 135]))
