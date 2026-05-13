import unittest


def normalize_tag(raw_tag: str) -> str:
    cleaned = raw_tag.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("Tag cannot be blank.")
    return cleaned


class NormalizeTagTests(unittest.TestCase):
    def test_normalizes_spaces_and_case(self) -> None:
        self.assertEqual(normalize_tag("  Bug Fix  "), "bug-fix")

    def test_rejects_blank_tag(self) -> None:
        with self.assertRaises(ValueError):
            normalize_tag("   ")


def explain_fix() -> str:
    return (
        "The bug happened when a blank tag became an empty string. "
        "The fix validates the cleaned tag before returning it. "
        "The regression test covers a normal tag and the blank edge case. "
        "It does not prove every tag policy; it protects this specific rule."
    )


if __name__ == "__main__":
    print(explain_fix())
    unittest.main(argv=["debugging-interview"], exit=False)
