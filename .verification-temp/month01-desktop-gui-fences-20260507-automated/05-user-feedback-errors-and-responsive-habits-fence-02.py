import unittest


def success_message(action: str, detail: str) -> str:
    cleaned_action = action.strip()
    cleaned_detail = detail.strip()
    if not cleaned_action or not cleaned_detail:
        raise ValueError("Action and detail are required.")
    return f"{cleaned_action}: {cleaned_detail}"


def validation_message(field_name: str, example: str) -> str:
    cleaned_field = field_name.strip()
    cleaned_example = example.strip()
    if not cleaned_field or not cleaned_example:
        return "Check the highlighted field and try again."
    return f"Enter {cleaned_field} such as {cleaned_example}."


class FeedbackTests(unittest.TestCase):
    def test_success_message_is_specific(self) -> None:
        self.assertEqual(
            success_message("Converted", "21.5 C became 70.7 F"),
            "Converted: 21.5 C became 70.7 F",
        )

    def test_success_message_requires_detail(self) -> None:
        with self.assertRaises(ValueError):
            success_message("Converted", " ")

    def test_validation_message_has_example(self) -> None:
        self.assertEqual(
            validation_message("a Celsius value", "21.5"),
            "Enter a Celsius value such as 21.5.",
        )


if __name__ == "__main__":
    unittest.main()
