APPROVED_VERBS = {"add", "clarify", "document", "fix", "refactor", "reject", "test", "update"}
VAGUE_WORDS = {"stuff", "things", "misc", "changes", "final", "perfect"}


def review_commit_subject(subject: str) -> list[str]:
    cleaned = " ".join(subject.strip().split())
    issues: list[str] = []

    if not cleaned:
        issues.append("subject is empty")
        return issues
    if len(cleaned) > 72:
        issues.append("subject is longer than 72 characters")
    first_word = cleaned.split()[0].lower()
    if first_word not in APPROVED_VERBS:
        issues.append("subject should start with a clear action verb")
    lowered = cleaned.lower()
    if any(word in lowered for word in VAGUE_WORDS):
        issues.append("subject uses vague or inflated wording")
    return issues


subjects = [
    "Add learning-entry validation",
    "update stuff",
    "Perfect final portfolio version with everything completed forever",
]

for subject in subjects:
    problems = review_commit_subject(subject)
    print(subject, "OK" if not problems else problems)