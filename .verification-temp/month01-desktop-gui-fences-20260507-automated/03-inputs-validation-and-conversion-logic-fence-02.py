import unittest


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


class ConverterTests(unittest.TestCase):
    def test_converts_common_values(self) -> None:
        self.assertEqual(celsius_to_fahrenheit_text("0"), "32.0 F")
        self.assertEqual(celsius_to_fahrenheit_text("100"), "212.0 F")

    def test_allows_surrounding_spaces(self) -> None:
        self.assertEqual(celsius_to_fahrenheit_text(" 21.5 "), "70.7 F")

    def test_rejects_blank_input(self) -> None:
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit_text("   ")

    def test_rejects_words(self) -> None:
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit_text("warm")


if __name__ == "__main__":
    unittest.main()
