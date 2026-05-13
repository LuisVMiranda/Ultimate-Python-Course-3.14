from dataclasses import dataclass


@dataclass(frozen=True)
class QualityGate:
    name: str
    command: str
    required: bool
    timeout_minutes: int
    protects_against: str


def review_gates(gates: list[QualityGate]) -> list[str]:
    findings: list[str] = []
    required_names = {gate.name for gate in gates if gate.required}

    if "unit-tests" not in required_names:
        findings.append("BLOCKER: unit-tests must be required")

    for gate in gates:
        if gate.timeout_minutes <= 0 or gate.timeout_minutes > 20:
            findings.append(f"REVIEW: {gate.name} needs a bounded timeout")
        if "secret" in gate.command.lower():
            findings.append(f"REVIEW: {gate.name} command may expose secrets")

    return findings or ["OK: gate set is reviewable"]


if __name__ == "__main__":
    gates = [
        QualityGate("unit-tests", "python -m unittest discover", True, 10, "logic regressions"),
        QualityGate("workflow-review", "python tools/review_workflow.py", True, 5, "unsafe CI config"),
    ]
    for line in review_gates(gates):
        print(line)