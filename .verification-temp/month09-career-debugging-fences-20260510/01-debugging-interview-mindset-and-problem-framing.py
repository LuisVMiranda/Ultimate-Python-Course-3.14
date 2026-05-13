from dataclasses import dataclass


PRIVATE_MARKERS = ("password", "secret", "token", "real customer")


@dataclass(frozen=True)
class DebugFrame:
    symptom: str
    expected: str
    actual: str
    evidence: str


def contains_private_marker(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in PRIVATE_MARKERS)


def frame_debug_prompt(frame: DebugFrame) -> list[str]:
    fields = {
        "symptom": frame.symptom,
        "expected": frame.expected,
        "actual": frame.actual,
        "evidence": frame.evidence,
    }
    missing = [name for name, value in fields.items() if not value.strip()]
    if missing:
        raise ValueError(f"Missing debugging fields: {', '.join(missing)}")

    combined = " ".join(fields.values())
    if contains_private_marker(combined):
        raise ValueError("Use fictional or sanitized debugging evidence.")

    return [
        f"Symptom: {frame.symptom}",
        f"Expected: {frame.expected}",
        f"Actual: {frame.actual}",
        f"Evidence: {frame.evidence}",
    ]


if __name__ == "__main__":
    prompt = DebugFrame(
        symptom="Task summary reports zero completed tasks.",
        expected="Two completed tasks should be counted.",
        actual="The completed count is 0.",
        evidence="Fictional input has two tasks marked done=True.",
    )
    for line in frame_debug_prompt(prompt):
        print(line)
