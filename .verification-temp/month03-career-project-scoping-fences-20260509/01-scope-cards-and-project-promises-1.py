from dataclasses import dataclass


@dataclass(frozen=True)
class ScopeCard:
    name: str
    audience: str
    promise: str
    included: tuple[str, ...]
    excluded: tuple[str, ...]


def review_scope(card: ScopeCard) -> list[str]:
    issues: list[str] = []
    if len(card.audience.split()) < 2:
        issues.append("Audience is too vague.")
    if len(card.promise.split()) < 5:
        issues.append("Promise needs more detail.")
    if not card.included:
        issues.append("At least one first-version feature is required.")
    if len(card.included) > 4:
        issues.append("First version has too many features.")
    if not card.excluded:
        issues.append("Name at least one out-of-scope item.")
    return issues


scope = ScopeCard(
    name="Practice Summary Helper",
    audience="Python learners",
    promise="turn fictional practice entries into a weekly progress summary",
    included=("Read local JSON entries", "Create a Markdown summary"),
    excluded=("User accounts", "Cloud sync", "Real private records"),
)

problems = review_scope(scope)
print("ready for planning" if not problems else problems)