# Randomness, Seeds, and Testable Rules

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `random.Random` to create game randomness.
- Explain the difference between unpredictable play and repeatable tests.
- Inject a random number generator into game setup.
- Avoid using game randomness for security-sensitive purposes.

## 🧠 Layman Explanation

Randomness is how a game surprises the player. A secret number should not be the same every time in normal play.

Tests are different. A test should behave the same way every time, or it becomes hard to trust. A seeded random generator lets a test replay the same "random" sequence on purpose.

> Key mental model: games need surprise for players, but tests need repeatability for developers.

## 🌍 Why This Matters

Randomness appears in enemy behavior, loot drops, card shuffles, procedural levels, and number games. If randomness is scattered through the code, bugs become hard to reproduce.

| Situation | Randomness Habit |
|---|---|
| Normal game session | Use an unseeded generator or a seed chosen outside the rules |
| Automated test | Use a fixed seed or a fake generator |
| Debugging a reported bug | Save the seed that reproduces the problem |
| Security token | Do not use `random`; use security-specific tools |

The standard `random` module is for simulation and gameplay-style randomness. It is deterministic and not suitable for cryptographic secrets.

## 📚 Concept Walkthrough

The safest beginner pattern is dependency injection. That means the setup function receives the random generator instead of reaching for global randomness everywhere.

| Pattern | Benefit |
|---|---|
| `rng = random.Random()` | Normal play gets its own generator |
| `rng = random.Random(123)` | Tests can replay the same results |
| Function receives `rng` | Game rules stay easier to test |
| No module-level secret | Restarting or testing is cleaner |

This also prepares learners for later game systems where the same seed can generate a repeatable level.

## 💻 Code Example

```python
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
```

The test uses a seed to prove repeatability. A real game session could use `random.Random()` without a fixed seed so the secret changes during normal play.

## ⚠️ Common Mistakes

- Creating the secret number at import time.
- Calling global random functions from many different places.
- Expecting unseeded random tests to behave the same every run.
- Using `random` for passwords, tokens, or security-sensitive values.
- Forgetting to validate the low and high bounds.

## 💡 Reminder

Inject randomness into setup code. Do not let every function secretly choose its own random behavior.

## 🧼 Clean-Code Lens

- Pass `random.Random` into setup functions.
- Keep random generation separate from rule comparison.
- Use fixed seeds only for tests, examples, and debugging.
- Raise clear errors for impossible ranges.
- Document when randomness is for gameplay, not security.

## 🧪 Practice Tasks

1. Add a `difficulty` label based on the size of the number range.
2. Write a test proving two different seeds can produce different setups.
3. Change `compare_guess()` to return full player-facing sentences.
4. Explain why the seeded debug demo should not be treated as a real secret.
5. Sketch how a seeded level generator might help reproduce a game bug.

## ✅ Knowledge Check

1. Why do tests often use fixed random seeds?
2. What does dependency injection mean in this lesson?
3. Why should `random` not be used for security tokens?
4. Which function owns the actual random number generation?
5. Why is `compare_guess()` easier to test than a function that also calls `randint()`?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: repeatable behavior, bug reproduction, stable tests
END

CHECK 2
BEGIN
  CONSIDER: pass rng into function, avoid hidden global dependency
END

CHECK 3
BEGIN
  WATCH: deterministic generator, use secrets for security
END

CHECK 4
BEGIN
  LOOK AT: create_secret, randint, rng parameter
END

CHECK 5
BEGIN
  CONSIDER: pure comparison, no random side effect, simple assertions
END
```

## 🔗 Resources

- [Official Python 3.14 random documentation](https://docs.python.org/3.14/library/random.html)
- [Official Python 3.14 secrets documentation](https://docs.python.org/3.14/library/secrets.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Randomness should be controlled at the boundary where a game session starts.
- Seeded randomness is valuable for tests and debugging.
- Gameplay randomness is not the same as security randomness.
