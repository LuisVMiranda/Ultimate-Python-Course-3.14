from dataclasses import dataclass


PRIVATE_MARKERS = ("real customer", "password", "secret", "private repo", "home address")
INFLATED_MARKERS = ("perfect", "guaranteed", "production ready", "job ready")


@dataclass(frozen=True)
class BehavioralAnswer:
    question: str
    situation: str
    action: str
    result: str
    reflection: str
    boundary: str


def review_behavioral_answer(answer: BehavioralAnswer) -> list[str]:
    blockers: list[str] = []
    fields = [
        answer.question,
        answer.situation,
        answer.action,
        answer.result,
        answer.reflection,
        answer.boundary,
    ]
    combined = " ".join(fields).lower()
    if len(answer.situation.split()) < 8:
        blockers.append("situation needs more context")
    if len(answer.action.split()) < 8:
        blockers.append("action needs specific steps")
    if len(answer.result.split()) < 6:
        blockers.append("result needs observable evidence")
    if len(answer.reflection.split()) < 6:
        blockers.append("reflection needs a learning point")
    if "does not prove" not in answer.boundary.lower():
        blockers.append("boundary should state what the story does not prove")
    for marker in PRIVATE_MARKERS:
        if marker in combined:
            blockers.append(f"private marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in combined:
            blockers.append(f"inflated claim marker found: {marker}")
    return blockers


answer = BehavioralAnswer(
    question="Tell me about a time you used feedback.",
    situation="A fictional mentor said my README explained features but not limitations clearly.",
    action="I added a limitations section, a privacy note, and a smaller setup example.",
    result="The README became easier to review and safer to share publicly.",
    reflection="I learned that honest boundaries make portfolio projects more credible.",
    boundary="This answer does not prove job readiness or production review experience.",
)

print(review_behavioral_answer(answer))