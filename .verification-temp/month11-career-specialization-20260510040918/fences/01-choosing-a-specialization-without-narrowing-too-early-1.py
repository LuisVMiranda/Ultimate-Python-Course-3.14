from dataclasses import dataclass


@dataclass(frozen=True)
class RealmOption:
    name: str
    interest: int
    evidence: int
    market_fit: int
    foundation_fit: int


def score_realm(option: RealmOption) -> int:
    scores = (option.interest, option.evidence, option.market_fit, option.foundation_fit)
    if any(score < 1 or score > 5 for score in scores):
        raise ValueError("Scores must be between 1 and 5.")
    return sum(scores)


def ranked_realms(options: list[RealmOption]) -> list[tuple[str, int]]:
    return sorted(((option.name, score_realm(option)) for option in options), key=lambda item: item[1], reverse=True)


choices = [
    RealmOption("Automation and Scripting", 5, 4, 4, 4),
    RealmOption("Data Science and Analysis", 4, 2, 4, 3),
    RealmOption("Web Development", 3, 3, 5, 4),
]

for name, score in ranked_realms(choices):
    print(f"{name}: {score}/20")