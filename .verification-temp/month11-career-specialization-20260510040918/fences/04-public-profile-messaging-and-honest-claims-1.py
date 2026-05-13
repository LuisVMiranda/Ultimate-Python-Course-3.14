import re


PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
INFLATED_CLAIMS = ("expert", "guaranteed hire", "production-ready", "fully secure", "certified")


def blocked_terms(text: str, blocked: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked if re.search(rf"\b{re.escape(term)}\b", lowered)]


def review_profile_message(text: str) -> list[str]:
    issues: list[str] = []
    if len(text.split()) < 20:
        issues.append("Add more context about focus, evidence, and boundaries.")
    if blocked_terms(text, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if blocked_terms(text, INFLATED_CLAIMS):
        issues.append("Remove inflated claims.")
    if "learning" not in text.lower() and "building" not in text.lower():
        issues.append("Describe current learning or building activity.")
    return issues


message = (
    "I am learning Python automation through local file, report, and validation projects. "
    "My portfolio focuses on dry-run workflows, clear READMEs, and tests for fictional examples."
)

print(review_profile_message(message) or ["Message looks ready for human review."])