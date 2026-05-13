from __future__ import annotations

import unittest


def calculate_priority_score(priority: str, customer_wait_days: int) -> int:
    cleaned_priority = priority.strip().title()
    base_scores = {"Low": 1, "Normal": 3, "High": 5}
    if cleaned_priority not in base_scores:
        raise ValueError("priority must be Low, Normal, or High")
    if customer_wait_days < 0:
        raise ValueError("customer wait days cannot be negative")
    if customer_wait_days > 30:
        raise ValueError("customer wait days is outside the review window")
    return base_scores[cleaned_priority] + min(customer_wait_days, 5)


class PriorityScoreExceptionTests(unittest.TestCase):
    def test_scores_valid_priority(self) -> None:
        self.assertEqual(calculate_priority_score("high", 2), 7)

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaisesRegex(ValueError, "priority must be"):
            calculate_priority_score("urgent", 2)

    def test_rejects_negative_wait_days(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            calculate_priority_score("Normal", -1)

    def test_rejects_outside_review_window(self) -> None:
        with self.assertRaisesRegex(ValueError, "outside the review window"):
            calculate_priority_score("Low", 45)


if __name__ == "__main__":
    unittest.main()
