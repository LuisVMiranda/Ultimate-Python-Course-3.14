from __future__ import annotations

import random
import string


SAFE_ALPHABET = string.ascii_letters + string.digits + " -_"


def normalize_tag(raw_tag: str) -> str:
    cleaned = raw_tag.strip().lower().replace(" ", "-")
    normalized = "".join(character for character in cleaned if character.isalnum() or character == "-")
    return normalized[:24].strip("-")


def make_generated_tags(seed: int, count: int, max_length: int) -> list[str]:
    generator = random.Random(seed)
    tags: list[str] = []
    for _ in range(count):
        length = generator.randint(0, max_length)
        tag = "".join(generator.choice(SAFE_ALPHABET) for _ in range(length))
        tags.append(tag)
    return tags


def test_generated_tags_normalize_within_budget() -> None:
    for raw_tag in make_generated_tags(seed=2026, count=25, max_length=40):
        normalized = normalize_tag(raw_tag)

        assert len(normalized) <= 24
        assert normalized == normalized.strip("-")
        assert all(character.isalnum() or character == "-" for character in normalized)


if __name__ == "__main__":
    test_generated_tags_normalize_within_budget()
    print("deterministic generated tag checks passed")