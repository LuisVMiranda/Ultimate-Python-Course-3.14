import unittest
from dataclasses import dataclass


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


class CounterTests(unittest.TestCase):
    def test_increment_tracks_clicks(self) -> None:
        counter = Counter()

        self.assertEqual(counter.increment(), 1)
        self.assertEqual(counter.increment(), 2)
        self.assertEqual(counter.label_text(), "2 clicks")

    def test_reset_returns_to_zero(self) -> None:
        counter = Counter(5)

        self.assertEqual(counter.reset(), 0)
        self.assertEqual(counter.label_text(), "0 clicks")


if __name__ == "__main__":
    unittest.main()
