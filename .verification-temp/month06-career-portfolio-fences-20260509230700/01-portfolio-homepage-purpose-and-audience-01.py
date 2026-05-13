from dataclasses import dataclass


REQUIRED_SIGNALS = ("python", "project", "learning")
BLOCKED_CLAIMS = ("expert", "guaranteed", "production ready", "hire me now")


@dataclass(frozen=True)
class PortfolioProfile:
    name: str
    headline: str
    summary: str
    audience: str


def review_profile(profile: PortfolioProfile) -> list[str]:
    findings: list[str] = []
    combined = f"{profile.headline} {profile.summary}".lower()

    if len(profile.name.split()) < 2:
        findings.append("Use a readable display name or portfolio label.")
    if len(profile.headline.split()) < 5:
        findings.append("Headline should explain the current learning focus.")
    for signal in REQUIRED_SIGNALS:
        if signal not in combined:
            findings.append(f"Add a concrete signal: {signal}.")
    for claim in BLOCKED_CLAIMS:
        if claim in combined:
            findings.append(f"Remove inflated claim: {claim}.")
    if "mentor" not in profile.audience.lower() and "recruiter" not in profile.audience.lower():
        findings.append("Name a realistic audience, such as mentor or recruiter.")

    return findings


profile = PortfolioProfile(
    name="Alex Rivera",
    headline="Python learner building small project evidence",
    summary="I am learning Python with local projects, clear READMEs, tests, and honest limitations.",
    audience="Mentors and junior-role recruiters",
)

print(review_profile(profile) or ["Profile draft is specific enough for review."])