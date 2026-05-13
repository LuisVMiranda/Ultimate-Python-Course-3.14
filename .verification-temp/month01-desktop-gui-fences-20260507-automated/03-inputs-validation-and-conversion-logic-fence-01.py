def celsius_to_fahrenheit_text(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if not cleaned:
        raise ValueError("Enter a Celsius value.")

    try:
        celsius = float(cleaned)
    except ValueError as exc:
        raise ValueError("Use a number such as 21.5.") from exc

    fahrenheit = (celsius * 9 / 5) + 32
    return f"{fahrenheit:.1f} F"


def demo() -> None:
    for sample in ["0", "21.5", "100"]:
        print(sample, "C ->", celsius_to_fahrenheit_text(sample))


if __name__ == "__main__":
    demo()
