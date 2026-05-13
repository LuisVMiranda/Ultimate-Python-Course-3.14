from dataclasses import dataclass


BLOCKED_MARKERS = ("password", "api key", "real customer", "home address", "guaranteed hire")
PROOF_WORDS = ("test", "readme", "report", "screenshot", "demo", "case study")


@dataclass(frozen=True)
class StoryBrief:
    project_title: str
    audience: str
    promise: str
    proof_points: tuple[str, ...]
    boundary: str


def combined_text(brief: StoryBrief) -> str:
    values = [brief.project_title, brief.audience, brief.promise, brief.boundary, *brief.proof_points]
    return " ".join(values).lower()


def review_story_brief(brief: StoryBrief) -> list[str]:
    findings: list[str] = []
    text = combined_text(brief)

    if len(brief.audience.split()) < 5:
        findings.append("audience needs a specific reader")
    if len(brief.promise.split()) < 8:
        findings.append("promise needs a concrete learning or project claim")
    if len(brief.proof_points) < 2:
        findings.append("include at least two proof points")
    if not any(word in text for word in PROOF_WORDS):
        findings.append("proof should mention tests, README, report, screenshot, demo, or case study")
    if not brief.boundary.strip():
        findings.append("include one honest boundary")

    for marker in BLOCKED_MARKERS:
        if marker in text:
            findings.append(f"blocked public marker found: {marker}")

    return findings


brief = StoryBrief(
    project_title="Learning Log Validator",
    audience="A mentor reviewing early Python portfolio evidence",
    promise="Shows that I can validate local learning records and explain privacy boundaries.",
    proof_points=("unittest checks for missing topics", "README setup notes", "JSON report example"),
    boundary="Local practice data only; no account synchronization or production deployment.",
)

findings = review_story_brief(brief)
print("ready for draft:", not findings)
print("findings:", findings)