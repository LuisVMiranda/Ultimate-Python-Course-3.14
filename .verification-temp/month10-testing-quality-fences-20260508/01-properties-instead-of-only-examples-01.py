from __future__ import annotations


def normalize_title(raw_title: str, max_length: int = 60) -> str:
    words = raw_title.strip().split()
    normalized = " ".join(words)
    return normalized[:max_length]


def generated_titles() -> list[str]:
    return [
        "",
        "   Payment failed   ",
        "Password      reset request",
        "\nRefund needed\t",
        "A" * 100,
        "Status: delayed!!!",
    ]


def test_normalized_titles_are_stripped_and_capped() -> None:
    for raw_title in generated_titles():
        normalized = normalize_title(raw_title)

        assert normalized == normalized.strip()
        assert "  " not in normalized
        assert len(normalized) <= 60


if __name__ == "__main__":
    test_normalized_titles_are_stripped_and_capped()
    print("property-style checks passed")