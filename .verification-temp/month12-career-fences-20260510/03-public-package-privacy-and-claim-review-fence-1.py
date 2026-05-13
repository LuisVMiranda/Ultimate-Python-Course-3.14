PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
UNSAFE_ACTIONS = ("apply automatically", "message recruiters", "publish automatically")
INFLATED_CLAIMS = ("guaranteed hiring", "senior-level", "fully secure", "production-ready")


def find_terms(text: str, terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in terms if term in lowered]


def review_public_text(text: str) -> dict[str, list[str]]:
    return {
        "private_markers": find_terms(text, PRIVATE_MARKERS),
        "unsafe_actions": find_terms(text, UNSAFE_ACTIONS),
        "inflated_claims": find_terms(text, INFLATED_CLAIMS),
    }


sample = "This sanitized project is practice evidence, not production-ready proof."
report = review_public_text(sample)
print(report)