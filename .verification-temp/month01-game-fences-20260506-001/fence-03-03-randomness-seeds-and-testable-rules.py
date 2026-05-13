from __future__ import annotations

import random
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class SecretSetup:
    low: int
    high: int
    secret: int


def create_secret(low: int, high: int, rng: random.Random) -> SecretSetup:
    if low > high:
        raise ValueError("low must be less than or equal to high")
    return SecretSetup(low=low, high=high, secret=rng.randint(low, high))


def compare_guess(secret: int, guess: int) -> str:
    if guess == secret:
        return "correct"
    if guess < secret:
        return "low"
    return "high"


class SecretSetupTests(unittest.TestCase):
    def test_seeded_randomness_is_repeatable(self) -> None:
        first = create_secret(1, 10, random.Random(22))
        second = create_secret(1, 10, random.Random(22))
        self.assertEqual(first, second)

    def test_invalid_range_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            create_secret(10, 1, random.Random(1))

    def test_compare_guess_returns_clear_feedback(self) -> None:
        self.assertEqual(compare_guess(5, 3), "low")
        self.assertEqual(compare_guess(5, 8), "high")
        self.assertEqual(compare_guess(5, 5), "correct")


if __name__ == "__main__":
    setup = create_secret(1, 10, random.Random(22))
    print(f"Debug demo secret from seed 22: {setup.secret}")
    unittest.main(argv=["ignored"], exit=False)
